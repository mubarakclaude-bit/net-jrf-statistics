import assert from 'node:assert/strict';
import { claimOutbox, deliverOutbox } from '../src/outbox.js';

class DB {
  constructor(rows) {
    this.rows = rows;
  }

  prepare(sql) {
    const db = this;
    return {
      bind(...args) {
        return {
          all: async () => ({
            results: db.rows
              .filter(row =>
                (row.state === 'pending' && (!row.retry_after || row.retry_after <= args[0])) ||
                (row.state === 'claimed' && row.claim_until < args[1])
              )
              .slice(0, args[2])
          }),
          run: async () => {
            let changes = 0;
            const index = sql.startsWith("UPDATE intake_outbox SET state='claimed'") ? 3
              : sql.startsWith("UPDATE intake_outbox SET state='sent'") ? 2
              : sql.startsWith("UPDATE intake_outbox SET state='pending'") ? 3
              : sql.startsWith("UPDATE intake_outbox SET state='blocked'") ? 1
              : -1;
            const row = db.rows.find(item => item.id === args[index]);

            if (sql.startsWith("UPDATE intake_outbox SET state='claimed'")) {
              const [token, until, updatedAt, id, now, expiredBefore] = args;
              if (row && (
                (row.state === 'pending' && (!row.retry_after || row.retry_after <= now)) ||
                (row.state === 'claimed' && row.claim_until < expiredBefore)
              )) {
                Object.assign(row, {
                  state: 'claimed', claim_token: token, claim_until: until,
                  attempts: (row.attempts || 0) + 1, updated_at: updatedAt
                });
                changes = 1;
              }
            } else if (sql.startsWith("UPDATE intake_outbox SET state='sent'")) {
              const [sentAt, updatedAt, id, token] = args;
              if (row && row.state === 'claimed' && row.claim_token === token) {
                Object.assign(row, {
                  state: 'sent', sent_at: sentAt, claim_token: null, claim_until: null,
                  retry_after: null, last_error: null, updated_at: updatedAt
                });
                changes = 1;
              }
            } else if (sql.startsWith("UPDATE intake_outbox SET state='pending'")) {
              const [retryAfter, error, updatedAt, id, token] = args;
              if (row && row.state === 'claimed' && row.claim_token === token) {
                Object.assign(row, {
                  state: 'pending', retry_after: retryAfter, claim_token: null,
                  claim_until: null, last_error: error, updated_at: updatedAt
                });
                changes = 1;
              }
            } else if (sql.startsWith("UPDATE intake_outbox SET state='blocked'")) {
              if (sql.includes('retry_limit_exceeded')) {
                const [updatedAt, id, maxPending, expiredBefore, maxClaimed] = args;
                if (row && row.id === id && (
                  (row.state === 'pending' && row.attempts >= maxPending) ||
                  (row.state === 'claimed' && row.claim_until < expiredBefore && row.attempts >= maxClaimed)
                )) {
                  Object.assign(row, {
                    state: 'blocked', claim_token: null, claim_until: null,
                    retry_after: null, updated_at: updatedAt, last_error: 'retry_limit_exceeded'
                  });
                  changes = 1;
                }
              } else {
                const [updatedAt, id, token] = args;
                if (row && row.state === 'claimed' && row.claim_token === token) {
                  Object.assign(row, {
                    state: 'blocked', claim_token: null, claim_until: null,
                    updated_at: updatedAt, last_error: 'invalid_payload'
                  });
                  changes = 1;
                }
              }
            }

            return { meta: { changes } };
          }
        };
      }
    };
  }
}

const row = (id, payload, attempts = 0) => ({
  id, job_id: id, payload_json: JSON.stringify(payload), state: 'pending', attempts,
  claim_token: null, claim_until: null, retry_after: null, created_at: '2026-01-01T00:00:00Z'
});

const rows = [
  row('a', { job_id: 'a', stage: 'extract', sha256: 'x' }),
  row('b', { job_id: 'b', stage: 'extract', sha256: 'y' }),
  row('c', { wrong: 'id' })
];
const db = new DB(rows);
const sent = [];
const result = await deliverOutbox(db, {
  send: async payload => {
    sent.push(payload);
    if (payload.job_id === 'b') throw Error('queue down');
  }
});
assert.equal(result.claimed, 3);
assert.equal(result.sent, 1);
assert.equal(result.failed, 2);
assert.equal(rows[0].state, 'sent');
assert.equal(rows[1].state, 'pending');
assert.ok(rows[1].retry_after);
assert.equal(rows[2].state, 'blocked');

rows[1].retry_after = null;
const retry = await deliverOutbox(db, { send: async payload => sent.push(payload) });
assert.equal(retry.sent, 1);
assert.equal(rows[1].state, 'sent');

const capped = row('d', { job_id: 'd' }, 12);
const expiredClaim = row('e', { job_id: 'e' }, 12);
expiredClaim.state = 'claimed';
expiredClaim.claim_token = 'stale-token';
expiredClaim.claim_until = '2026-01-01T00:00:00.000Z';
const capdb = new DB([capped, expiredClaim]);
const cap = await claimOutbox(capdb, { limit: 2 });
assert.equal(cap.length, 0);
assert.equal(capped.state, 'blocked');
assert.equal(expiredClaim.state, 'blocked', 'expired claims at the retry ceiling must not remain stuck');
assert.equal(expiredClaim.claim_token, null);

const bounded = await claimOutbox(db, { limit: 500 });
assert.equal(bounded.length, 0);
console.log('outbox backoff, retry ceiling, recovery, payload validation and bounded claiming tests passed');

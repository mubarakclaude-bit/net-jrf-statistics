import assert from "node:assert/strict";
import worker from "../src/index.js";

const id = "12345678-1234-1234-1234-123456789abc";
const sourceText = "verified source for retry";
const bytes = new TextEncoder().encode(sourceText);

const sha = async value => {
  const digest = await crypto.subtle.digest("SHA-256", value);
  return [...new Uint8Array(digest)]
    .map(byte => byte.toString(16).padStart(2, "0"))
    .join("");
};
const hash = await sha(bytes);

function makeDb(status = "blocked_infrastructure") {
  const state = {
    job: {
      id,
      status,
      source_sha256: hash,
      object_key: "incoming/source",
      source_size: bytes.byteLength
    },
    events: [],
    outbox: [["prior-dispatch"]]
  };

  const db = {
    state,
    prepare(sql) {
      return {
        bind(...args) {
          return {
            first: async () => state.job,
            run: async () => {
              let changes = 0;
              if (sql.startsWith("UPDATE intake_jobs SET status='queued'")) {
                const [updated, jobId, oldStatus] = args;
                if (jobId === state.job.id && oldStatus === state.job.status) {
                  state.job.status = "queued";
                  state.job.updated_at = updated;
                  changes = 1;
                }
              } else if (sql.startsWith("INSERT INTO intake_events")) {
                state.events.push(args);
                changes = 1;
              } else if (sql.startsWith("INSERT INTO intake_outbox")) {
                state.outbox.push(args);
                changes = 1;
              }
              return { meta: { changes } };
            }
          };
        }
      };
    },
    batch: async statements => Promise.all(statements.map(statement => statement.run()))
  };
  return db;
}

const bucketFor = data => ({
  get: async key => key === "incoming/source"
    ? { arrayBuffer: async () => data.buffer.slice(data.byteOffset, data.byteOffset + data.byteLength) }
    : null
});

const env = {
  INTAKE_TOKEN: "secret",
  JOBS_DB: makeDb(),
  SOURCE_BUCKET: bucketFor(bytes),
  PROCESSING_QUEUE: { send: async () => { throw Error("unused"); } },
  PROCESSOR_URL: "https://processor/process",
  PROCESSOR_TOKEN: "secret"
};

const res = await worker.fetch(
  new Request(`https://intake/jobs/${id}/retry`, {
    method: "POST",
    headers: { authorization: "Bearer secret" }
  }),
  env
);
assert.equal(res.status, 202);
assert.equal(env.JOBS_DB.state.job.status, "queued");
assert.equal(env.JOBS_DB.state.outbox.length, 2, "manual retry must append a fresh outbox record even after initial dispatch");
assert.ok(env.JOBS_DB.state.events.some(event => event[1] === "manual_retry_requested"));

const badDb = makeDb();
const badEnv = {
  ...env,
  JOBS_DB: badDb,
  SOURCE_BUCKET: bucketFor(new TextEncoder().encode("tampered"))
};
const bad = await worker.fetch(
  new Request(`https://intake/jobs/${id}/retry`, {
    method: "POST",
    headers: { authorization: "Bearer secret" }
  }),
  badEnv
);
assert.equal(bad.status, 422);
assert.equal(badDb.state.job.status, "blocked_infrastructure");

console.log("manual retry integrity and durable intent tests passed");

#!/usr/bin/env python3
# Lesson 10A.1 — CSO, NSSO, NSO, MoSPI, NSC (Unit X, Indian Statistical System).
#
# Every institutional fact here was checked against sources in October 2026, not
# recalled: MoSPI's own "Know Your Ministry" document (Feb 2025) for the ministry's
# two wings and the three NSO wings, the PIB release of 2026 for the base-year
# revisions, and the NSC pages for its composition and status. Where a fact changes
# with the incumbent — who chairs the NSC today — the lesson teaches the seat, not
# the name.
import json, io, datetime

def P(*x): return list(x)

SC = []

# ---------------------------------------------------------------- 1 foundation
SC.append(dict(
  kind="foundation", id="s0", title="Before the lesson — four things it will assume", mins=5,
  objective="Separate the four kinds of body this topic keeps apart: a ministry, an office, a commission and an institute.",
  body=P(
   "This is the one topic in the paper where nothing has to be derived and everything has to be right. The questions are "
   "single facts — which body does what, which year, which merger — and they are either known or they are not.",
   "After a gap the usual problem is not that the names are forgotten but that they have blurred together: ministry, office, "
   "commission and institute get used as if they were the same kind of thing. They are not, and almost every trap in this "
   "topic lives in that confusion. Four checks, then the lesson proper."),
  items=[
   dict(ask="What is the difference between a ministry, an office under it, and a commission?",
     recall="A ministry is the political and administrative unit of government, headed by a minister with a Secretary under "
            "him. An office is the executive machinery inside a ministry that actually produces the work. A commission is an "
            "advisory body set up to oversee or recommend, standing outside the executive line of command.",
     refresh=P(
      "Hold the three apart by asking who takes the decision, who does the work, and who is consulted.",
      "MoSPI is the ministry: it has a minister, a Secretary, a budget and the authority. The NSO is the office inside it "
      "that compiles the national accounts and runs the surveys. The NSC is the commission: it advises on standards, "
      "priorities and quality, and recommends — it does not run surveys itself.",
      "The Indian Statistical Institute is a fourth kind of thing again — an institution of national importance, an academic "
      "body, not part of the ministry at all. Keeping these four apart is most of this topic.")),
   dict(ask="What does it mean for a body to be statutory, and what is the NSC?",
     recall="A statutory body is created by an Act of Parliament and draws its powers from that Act. The NSC was created by "
            "a government resolution, not an Act, so it is non-statutory — an executive body whose authority is the "
            "government's own order.",
     refresh=P(
      "Three ways a body comes into being: a constitutional body is named in the Constitution (the Election Commission, the "
      "CAG); a statutory body is created by an Act (the SEBI, the UGC); an executive or non-statutory body is created by a "
      "government resolution or order, which the government can amend at will.",
      "The NSC sits in the third category. A draft NSC Bill to give it statutory standing has been discussed for years and "
      "has not been enacted, so 'the NSC is a statutory body' is false as the paper stands.",
      "This is exactly the kind of distinction a one-mark question is built on, because it can be tested in four words.")),
   dict(ask="What is a base year in an index, and why does it get revised?",
     recall="The base year is the reference period whose value is set to 100 (or whose prices and weights the series is "
            "built on). It is revised periodically so that the basket, the weights and the methods reflect the economy as it "
            "is now rather than a decade ago.",
     refresh=P(
      "An index number compares the present with a fixed reference point. If the CPI basket still weights what households "
      "bought in 2012, it measures a cost of living nobody has any more — the share spent on telecommunications, on "
      "processed food, on fuel has all moved.",
      "So the base is periodically shifted forward and the series is recomputed. This matters for this topic because the "
      "base years and the dates of their revision are precisely what gets asked.",
      "Carry the distinction between the base year of an index (CPI, IIP) and the base year of the national accounts (GDP). "
      "They are revised on separate exercises, though in 2026 all three moved together.")),
   dict(ask="What is a sample survey round, and what is a census?",
     recall="A census enumerates every unit in the population. A sample survey covers a probability sample and infers the "
            "whole from it. The NSS runs in numbered rounds, each round a fresh survey on a stated subject, typically "
            "spanning a year.",
     refresh=P(
      "The Population Census is a complete count, conducted by the Registrar General and Census Commissioner under the "
      "Census Act, 1948 — not by MoSPI. That division of labour is itself examinable.",
      "The National Sample Survey is a sample, run by the NSS wing of the NSO, and its rounds are numbered consecutively "
      "from the first in 1950–51. A round has a subject: consumption expenditure, employment and unemployment, health, "
      "and so on, with the subjects rotating on a cycle.",
      "So 'the NSS conducts the Census' is false, and so is 'the Census is a large sample survey'. Each sentence crosses "
      "the line this check exists to draw."))]))

# ---------------------------------------------------------------- 2 intuition
SC.append(dict(
  kind="intuition", id="s1", title="Who actually produces the number in the headline?", mins=4,
  objective="See the statistical system as a chain of bodies, each with one job, rather than a list of acronyms.",
  body=P(
   "A headline says retail inflation was 3.1% last month. Before that number existed, somebody had to decide what a "
   "representative household buys, send people to specific shops in specific towns to record prices, check the returns, "
   "compute an index against a reference year, and publish it on a fixed date whether the number is convenient or not.",
   "Every one of those steps belongs to a named body, and the exam asks which. The price collectors are the field arm. The "
   "index is compiled by the price statistics side of the National Statistics Office. The ministry above it is MoSPI. The "
   "body that reviews whether the method is sound and the release calendar is being honoured is the National Statistical "
   "Commission, which recommends but does not compile.",
   "That is the whole architecture: a ministry with two wings, a statistics office inside it that does the work, and a "
   "commission alongside that advises on standards. Everything else in this topic is detail hung on that frame.",
   "There is one more thing worth noticing before the names start. This system is unusually old. India was running a "
   "national sample survey in 1950, three years after independence, when very few countries ran one at all, and the "
   "machinery built then is still recognisable in the machinery now. The questions about dates are really questions about "
   "that continuity."),
  aside=dict(h="The sentence to carry into the exam",
    body="MoSPI decides and funds, the NSO produces, the NSC advises. A question that attributes compilation to the "
         "Commission, or policy to the field staff, is testing exactly this line."),
  ask=dict(q="Why is it a problem if the body that compiles a statistic is also the only body that judges its quality?",
    nudge="Think about who is embarrassed when a number comes out badly, and who would have to admit it.")))

# ---------------------------------------------------------------- 3 theory: the frame
SC.append(dict(
  kind="theory", id="s2", title="The ministry and its two wings", mins=7,
  objective="Fix MoSPI's structure: when it was formed, its two wings, and what the non-statistical wing does.",
  blocks=[
   dict(t="def", h="MoSPI", body="The Ministry of Statistics and Programme Implementation became an independent ministry on "
     "15 October 1999, formed by merging the Department of Statistics with the Department of Programme Implementation. "
     "That merger is why a statistics ministry also monitors infrastructure projects and an MP's local area scheme — the "
     "second half of its name is not decoration."),
   dict(t="step", h="Wing 1 — Statistics, which is the NSO",
     body="The statistics wing is the National Statistics Office. It carries three sub-wings, each headed by a Director "
          "General: Central Statistics (economic statistics, national accounts, social statistics, price statistics), "
          "National Sample Survey (household surveys, enterprise surveys, field operations, coordination and quality "
          "control), and Data Governance (capacity development, international cooperation, administrative statistics, "
          "data informatics, the subordinate statistical service)."),
   dict(t="step", h="Wing 2 — Programme Implementation",
     body="Two sub-wings. The Infrastructure and Project Monitoring Division monitors eleven key infrastructure sectors and "
          "every central sector project costing ₹150 crore or more. The MPLADS Division runs the Members of Parliament "
          "Local Area Development Scheme, under which each MP has ₹5 crore a year for works recommended in the "
          "constituency; it has been administered end to end through the eSAKSHI portal since April 2023. The Twenty "
          "Point Programme is also monitored from this wing."),
   dict(t="note", h="Why the second wing is examinable",
     body="Candidates revise the statistics half and skip the rest, so the ₹150 crore threshold and the ₹5 crore MPLADS "
          "entitlement are favourite one-mark questions precisely because they sit in the half nobody reads."),
   dict(t="trap", h="The ministry is not the office",
     body="MoSPI is the ministry; the NSO is its statistics wing. 'The NSO is a ministry' and 'MoSPI conducts the NSS "
          "rounds' are both wrong, the second subtly so: the rounds are conducted by the NSS wing of the NSO, which sits "
          "inside MoSPI.")],
  flow=dict(caption="MoSPI, end to end — the two wings and what hangs under each",
    nodes=[
      dict(id="m", r=0, c=1, w=2, label="MoSPI (1999)", kind="start"),
      dict(id="s", r=1, c=0, w=2, label="Statistics wing = NSO", kind="step"),
      dict(id="p", r=1, c=2, w=2, label="Programme Implementation wing", kind="step"),
      dict(id="cs", r=2, c=0, label="Central Statistics", kind="note"),
      dict(id="ns", r=2, c=1, label="National Sample Survey", kind="note"),
      dict(id="dg", r=3, c=0, label="Data Governance", kind="note"),
      dict(id="ip", r=2, c=2, label="Infrastructure & project monitoring", kind="note"),
      dict(id="mp", r=2, c=3, label="MPLADS", kind="note")],
    edges=[dict({"from":"m","to":"s"}), dict({"from":"m","to":"p"}),
           dict({"from":"s","to":"cs"}), dict({"from":"s","to":"ns"}),
           dict({"from":"s","to":"dg"}), dict({"from":"p","to":"ip"}), dict({"from":"p","to":"mp"})])))

# ---------------------------------------------------------------- 4 theory: history
SC.append(dict(
  kind="theory", id="s3", title="Three dates that carry the whole history", mins=6,
  objective="Place the NSS, the CSO and the 2019 merger on a line, and say what survived each change.",
  blocks=[
   dict(t="formula", h="1950 — the first National Sample Survey",
     body="Launched on P. C. Mahalanobis's design, three years after independence. The NSS directorate was placed under the "
          "Cabinet Secretariat in 1957. The round numbering runs continuously from that first survey, which is why the "
          "rounds are now in the eighties."),
   dict(t="formula", h="1951 — the Central Statistical Organisation",
     body="Set up to compile the national accounts, following the National Income Committee that had been constituted to "
          "put national income estimation on a proper footing. The CSO is the ancestor of today's Central Statistics wing."),
   dict(t="formula", h="2019 — the merger into the NSO",
     body="On 23 May 2019 the CSO and the NSSO were merged into a single National Statistics Office under MoSPI. The names "
          "CSO and NSSO survive in older papers and in everyday speech, but as organisations they were folded into the NSO."),
   dict(t="assume", h="What the merger was for, and what was said against it",
     body="The stated purpose was to end duplication and give one office end-to-end responsibility from survey design to "
          "release. The criticism at the time was that it removed a layer of separation between the body that designs a "
          "survey and the body that publishes its results. A question may ask for either; both are defensible as fact "
          "about the debate, not as a verdict."),
   dict(t="trap", h="Dates that get swapped",
     body="The survey came first (1950), the national accounts office second (1951). Candidates routinely reverse them "
          "because the CSO sounds more senior. And the ministry (1999) is younger than both by half a century.")],
  scenario=dict(
    teaser="A household consumption survey nobody had run for eleven years.",
    title="HCES 2022-23 and the eleven-year gap",
    body=P(
      "The Household Consumption Expenditure Survey is how India learns what households actually spend on, and the weights "
      "in the consumer price index ultimately rest on it. A round was conducted in 2017-18 and its results were not "
      "released; the government held that the data quality was inadequate, while critics held that the findings were "
      "inconvenient. Either way the published series had a hole in it.",
      "The next round was conducted in 2022-23 and its results were released in February 2024 — the first full consumption "
      "survey published since 2011-12. Eleven years is a very long time in a changing economy, and everything that depends "
      "on the consumption basket had been running on stale weights in the meantime.",
      "That is the practical reason the release calendar and the independence of the statistical system are treated as "
      "serious questions rather than administrative detail, and it is why the National Statistical Commission's advisory "
      "role over standards and dissemination keeps appearing in the news and in the paper.",
      "For the exam the facts to carry are plain: HCES 2022-23, results released February 2024, the previous published "
      "round 2011-12, and the 2017-18 round withheld."),
    close="A gap in a survey series is not an academic matter: every index that uses its weights ages with it.")))

# ---------------------------------------------------------------- 5 recall
SC.append(dict(
  kind="recall", id="s4", title="Pause and recall", mins=3,
  objective="Retrieve the frame before the detail piles up — retrieval is what fixes institutional facts.",
  intro="Answer each one out loud before you look. Covering the answer and guessing badly is worth more than reading the "
        "answer cleanly, because this topic is tested entirely on retrieval.",
  items=[
   dict(q="When did MoSPI become an independent ministry, and by merging what?",
     a="15 October 1999, by merging the Department of Statistics and the Department of Programme Implementation."),
   dict(q="What are MoSPI's two wings?",
     a="The Statistics wing, which is the National Statistics Office, and the Programme Implementation wing."),
   dict(q="What were the CSO and the NSSO, and what happened to them?",
     a="The CSO (1951) compiled the national accounts; the NSSO ran the sample surveys. They were merged into the National "
       "Statistics Office on 23 May 2019."),
   dict(q="Is the National Statistical Commission statutory?",
     a="No. It was created by a government resolution of 1 June 2005 and became effective in 2006; a bill to make it "
       "statutory has been drafted but not enacted."),
   dict(q="Which body conducts the Population Census?",
     a="The Registrar General and Census Commissioner of India, under the Ministry of Home Affairs — not MoSPI.")]))

# ---------------------------------------------------------------- 6 theory: NSC
SC.append(dict(
  kind="theory", id="s5", title="The National Statistical Commission", mins=7,
  objective="State how the NSC was created, who sits on it, what it does, and the one word that limits it.",
  blocks=[
   dict(t="def", h="Where it came from",
     body="A commission chaired by Dr C. Rangarajan reviewed the Indian statistical system and reported in 2001. Its central "
          "recommendation was a permanent body to set standards and oversee quality. The government acted on it by a "
          "resolution dated 1 June 2005, and the National Statistical Commission came into effect in 2006."),
   dict(t="formula", h="Composition",
     body="A part-time Chairperson and four part-time Members, each with specialisation in a statistical field; one "
          "ex-officio Member (the CEO of NITI Aayog); and the Chief Statistician of India — who is also Secretary to the "
          "Government of India in MoSPI — as Secretary to the Commission. Five appointed seats plus one ex-officio, with "
          "the CSI as Secretary: that arithmetic is the question."),
   dict(t="step", h="What it does",
     body="Evolves policies, priorities and standards for official statistics; works with central and state agencies to "
          "improve the quality of statistical products and processes; and advises on the dissemination and release "
          "calendar. It recommends; it does not compile and it does not command."),
   dict(t="trap", h="Non-statutory",
     body="The single most examined fact about the NSC. It is an executive body created by resolution, not an Act, so it "
          "has no statutory powers over the agencies it advises. Any option calling it a constitutional or statutory body "
          "is wrong."),
   dict(t="note", h="Names change, seats do not",
     body="Who chairs the Commission changes every few years, and a paper is unlikely to ask. What it will ask is the "
          "number of members, the ex-officio seat, who acts as Secretary, and the status of the body.")],
  flow=dict(caption="How an official number reaches the public, and where the Commission sits",
    nodes=[
      dict(id="d", r=0, c=0, label="Survey designed (SDRD / NSS wing)", kind="start"),
      dict(id="f", r=1, c=0, label="Field collection (FOD)", kind="step"),
      dict(id="p", r=2, c=0, label="Processing and validation", kind="step"),
      dict(id="c", r=3, c=0, label="Compiled and published by NSO", kind="step"),
      dict(id="u", r=4, c=0, label="Public, RBI, researchers", kind="end"),
      dict(id="n", r=2, c=2, w=2, label="NSC advises on standards, quality, release calendar", kind="decision")],
    edges=[dict({"from":"d","to":"f"}), dict({"from":"f","to":"p"}), dict({"from":"p","to":"c"}),
           dict({"from":"c","to":"u"}), dict({"from":"n","to":"c","label":"recommends"})])))

# ---------------------------------------------------------------- 7 completion
SC.append(dict(
  kind="completion", id="s6", title="Your turn — fill the frame from memory", mins=6,
  objective="Reproduce the architecture without the page in front of you.",
  problem="A colleague asks you to explain, in five sentences, who produces India's official statistics. Fill the gaps.",
  steps=[
   dict(say="Name the ministry and its year.",
     blank=dict(prompt="Which ministry, and in what year did it become independent?",
       answer="MoSPI, 1999", accept=["MoSPI 1999","Ministry of Statistics and Programme Implementation, 1999",
         "Ministry of Statistics and Programme Implementation 1999","MoSPI, 15 October 1999","MOSPI 1999"],
       hint="The merger of two departments, in the last year of the 1990s."),
     why="Fixing the ministry first gives everything else a place to hang."),
   dict(say="Name its statistics wing, and the two bodies it was made from.",
     blank=dict(prompt="Which office, formed by merging which two?",
       answer="NSO, from the CSO and the NSSO",
       accept=["NSO from CSO and NSSO","National Statistics Office, CSO and NSSO","NSO, CSO and NSSO",
               "National Statistics Office from the CSO and NSSO","NSO (CSO + NSSO)"],
       hint="One office since 2019; before that a national accounts body and a survey body."),
     why="The merger date is the single most asked fact in this topic."),
   dict(say="State the year of that merger.",
     blank=dict(prompt="In which year were the CSO and NSSO merged?", answer="2019",
       accept=["2019","23 May 2019","May 2019"], hint="Between the 2017-18 survey that was withheld and the pandemic."),
     why="If you can only carry one date from this lesson, carry this one."),
   dict(say="Name the advisory body and say what limits it.",
     blank=dict(prompt="Which commission, and what is its legal status?",
       answer="NSC, non-statutory",
       accept=["NSC non-statutory","National Statistical Commission, non-statutory",
               "NSC, not statutory","National Statistical Commission non statutory","NSC — non-statutory"],
       hint="Created by a resolution rather than an Act."),
     why="The status is the examinable half; the name alone is not worth a mark."),
   dict(say="Say who conducts the Census, since it is not this ministry.",
     blank=dict(prompt="Which office conducts the Population Census?",
       answer="Registrar General and Census Commissioner",
       accept=["Registrar General of India","RGI","Registrar General and Census Commissioner of India",
               "Office of the Registrar General","RGI, Ministry of Home Affairs"],
       hint="It sits under the Ministry of Home Affairs, not MoSPI."),
     why="The boundary between the census and the sample survey is where a third of the traps live.")],
  after="Five sentences, five facts: ministry and year, office and merger, merger year, commission and status, and the "
        "one big thing that belongs to somebody else."))

# ---------------------------------------------------------------- 8 theory: what NSO publishes
SC.append(dict(
  kind="theory", id="s7", title="What the NSO actually publishes, and the 2026 base revision", mins=8,
  objective="Attach the main releases to the right body and carry the current base years.",
  blocks=[
   dict(t="step", h="The regular releases",
     body="National Accounts, including the GDP estimates on their fixed calendar of advance, provisional and revised "
          "estimates; the Index of Industrial Production monthly; the Consumer Price Index monthly; the Periodic Labour "
          "Force Survey; the Annual Survey of Industries; and the household and enterprise survey rounds of the NSS."),
   dict(t="formula", h="The 2026 base-year revision",
     body="MoSPI revised the base years of all three headline series together. The new CPI series, base year 2024, was "
          "released on 12 February 2026. The new GDP series, base year 2022-23, was released on 27 February 2026. The new "
          "IIP series, base year 2022-23, was scheduled for May 2026. The series they replaced were on 2011-12 for GDP and "
          "IIP and 2012 for the CPI."),
   dict(t="note", h="Which index belongs to whom",
     body="The CPI (Rural, Urban and Combined) is compiled by the NSO. The CPI for Industrial Workers is compiled by the "
          "Labour Bureau, a different body under a different ministry. The Wholesale Price Index belongs to the Office of "
          "the Economic Adviser in the Ministry of Commerce and Industry. Three price indices, three owners — a standing "
          "source of questions."),
   dict(t="step", h="Recent changes worth knowing",
     body="The Periodic Labour Force Survey moved to monthly bulletins from January 2025. NSS rounds have moved to "
          "tablet-based computer-assisted personal interviewing under the Statistical System Strengthening Programme "
          "launched in 2024, the 80th round being the first conducted fully that way."),
   dict(t="trap", h="The inflation target is the RBI's, not MoSPI's",
     body="MoSPI compiles the CPI; the 4% target with a ±2% tolerance band is the monetary policy framework operated by "
          "the Reserve Bank. Compiling the measure and targeting it are two different institutions' jobs.")],
  scenario=dict(
    teaser="In 2026 three headline series changed their base year, two of them in the same month.",
    title="Why a base year revision is a national event",
    body=P(
      "On 12 February 2026 the consumer price index moved to a 2024 base, and on 27 February the national accounts moved to "
      "a 2022-23 base, with the industrial production index following in May. Three numbers that anchor monetary policy, "
      "budget forecasting and every contract indexed to inflation were recomputed in the space of a few weeks.",
      "A base revision is not a cosmetic update. It changes the basket of goods the price index tracks and the weights "
      "attached to them, and it changes the sectoral composition the national accounts are built from. Growth rates before "
      "and after a revision are not strictly comparable, which is why the ministry runs consultative workshops and "
      "publishes back-series before the switch rather than announcing it on the day.",
      "The deeper reason the exercise matters is comparability over time against relevance to the present. Keep an old base "
      "and the series stays comparable but drifts away from the economy it is supposed to measure; move the base and the "
      "measure becomes relevant but the long series acquires a joint. Every statistical office in the world lives with "
      "that trade-off, and manages it by revising on a regular cycle rather than when the numbers become embarrassing.",
      "For the paper, carry the three new base years and the two dates. For understanding, carry the trade-off, because "
      "that is what a question about 'why revise the base year' is actually asking."),
    close="A base year is a promise about what the index is measuring, and it has to be renewed before it expires.")))

# ---------------------------------------------------------------- 9 guided
SC.append(dict(
  kind="guided", id="s8", title="Route each task to the right body", mins=6,
  objective="Apply the architecture rather than recite it — the format most likely to appear as a matching question.",
  problem="For each task, name the body responsible: (a) compiling the all-India Consumer Price Index; (b) enumerating "
          "every person in the country; (c) recommending the standards an official statistic must meet; (d) monitoring a "
          "central sector project costing ₹300 crore; (e) compiling the Consumer Price Index for Industrial Workers.",
  hints=["Sort them first into three buckets: statistics production, advice on standards, and things that belong to "
         "another ministry altogether.",
         "Two of the five are not done by the National Statistics Office at all. One is the census; the other is a price "
         "index with a different owner.",
         "For (d), remember which wing of MoSPI the project monitoring sits in, and what its cost threshold is."],
  solution=[
   dict(say="(a) The price statistics side of Central Statistics, within the NSO, under MoSPI.",
     math="CPI (Rural / Urban / Combined) → NSO"),
   dict(say="(b) The Registrar General and Census Commissioner of India, under the Ministry of Home Affairs.",
     math="Population Census → RGI, not MoSPI"),
   dict(say="(c) The National Statistical Commission, which recommends rather than compiles.",
     math="Standards and quality → NSC (non-statutory)"),
   dict(say="(d) The Infrastructure and Project Monitoring Division of the Programme Implementation wing: ₹300 crore is "
            "above the ₹150 crore threshold at which central sector projects are monitored.",
     math="₹300 crore > ₹150 crore → IPMD"),
   dict(say="(e) The Labour Bureau, under the Ministry of Labour and Employment.",
     math="CPI-IW → Labour Bureau, not NSO")],
  answer="NSO; RGI; NSC; IPMD (Programme Implementation wing); Labour Bureau.",
  check="Two of the five sit outside MoSPI entirely. If you placed all five inside the ministry, you have merged the "
        "system with the government."))

# ---------------------------------------------------------------- 10 trapcheck
SC.append(dict(
  kind="trapcheck", id="s9", title="Six statements — verdict on each before you look", mins=6,
  objective="Meet the exact wordings that make a true statement false.",
  intro="Each of these is either the standard fact or a one-word corruption of it. Decide before opening the reason.",
  items=[
   dict(claim="The National Statistical Commission is a statutory body established by an Act of Parliament.", tf=False,
     why="It was created by a government resolution dated 1 June 2005 and is non-statutory. A bill to give it statutory "
         "standing has been drafted but not enacted."),
   dict(claim="The NSO was formed in 2019 by merging the CSO and the NSSO.", tf=True,
     why="23 May 2019, under MoSPI. The older names survive in speech and in past papers, but the organisations were merged."),
   dict(claim="MoSPI conducts the Population Census every ten years.", tf=False,
     why="The Census is conducted by the Registrar General and Census Commissioner of India under the Ministry of Home "
         "Affairs. MoSPI runs sample surveys, not the complete enumeration."),
   dict(claim="The Chief Statistician of India serves as Secretary to the National Statistical Commission.", tf=True,
     why="The CSI, who is also Secretary to the Government of India in MoSPI, acts as Secretary of the Commission."),
   dict(claim="The Consumer Price Index for Industrial Workers is compiled by the National Statistics Office.", tf=False,
     why="CPI-IW is compiled by the Labour Bureau under the Ministry of Labour and Employment. The NSO compiles CPI Rural, "
         "Urban and Combined."),
   dict(claim="The Programme Implementation wing of MoSPI monitors central sector projects costing ₹150 crore and above.", tf=True,
     why="That is the Infrastructure and Project Monitoring Division's remit, alongside eleven key infrastructure sectors.")]))

# ---------------------------------------------------------------- 11 guided transfer
SC.append(dict(
  kind="guided", id="s10", title="Transfer — a case the lesson has not shown you", mins=6,
  objective="Reason from the architecture to a situation you have not been given the answer to.",
  problem="A state government publishes an employment figure that contradicts the national survey. A newspaper asks who "
          "can settle the discrepancy, and whether the Centre can compel the state to change its method. Answer both "
          "parts using what you know about how the system is constituted.",
  hints=["The question is about authority, not about statistics. Start by asking which bodies have any authority at all.",
         "One body's whole job is standards and quality across central and state agencies. Ask what instrument it holds.",
         "Recall what 'non-statutory' means in practice when the other party is a state government."],
  solution=[
   dict(say="The body whose remit covers this is the NSC: evolving standards and working with central and state agencies "
            "on the quality of statistical products is exactly its stated function.",
     math="Discrepancy in method → NSC's remit"),
   dict(say="But the NSC is non-statutory. It can examine the methods, recommend a standard and publish its view; it has "
            "no power to direct a state government to adopt it.",
     math="Non-statutory → recommends, cannot compel"),
   dict(say="Nor can MoSPI simply order it. Statistics appears in the Union, State and Concurrent lists in different "
            "respects, and a state's own statistical system is its own. The practical instruments are the Indian "
            "Statistical Service cadre, common concepts and definitions, central funding of state capability and "
            "publication of the divergence — persuasion and transparency rather than command.",
     math="Centre → standards, funding, publication; not direction")],
  answer="The NSC is the right forum, but it can only recommend; neither it nor MoSPI can compel a state to change its "
         "method, so the lever is standard-setting, capability support and publishing the difference.",
  check="If your answer was 'the NSC can order the state to comply', the word non-statutory has not landed yet. That is "
        "the single idea this transfer is testing."))

# ---------------------------------------------------------------- 12 summary
SC.append(dict(
  kind="summary", id="s11", title="What you should now be able to do unaided", mins=3,
  objective="Compress the topic to what will survive until the exam.",
  body=P(
   "Name the ministry, its year and its two wings: MoSPI, 1999, Statistics (the NSO) and Programme Implementation.",
   "Place the three dates on a line: the first National Sample Survey in 1950, the Central Statistical Organisation in "
   "1951, the merger of the CSO and NSSO into the NSO on 23 May 2019.",
   "State the NSC's origin, composition and limit: recommended by the Rangarajan commission's 2001 review, created by "
   "resolution on 1 June 2005, effective 2006; a part-time chairperson, four part-time members, the CEO of NITI Aayog "
   "ex-officio, the Chief Statistician of India as Secretary; non-statutory throughout.",
   "Attach each release to its owner: national accounts, IIP, CPI (Rural, Urban, Combined), PLFS and ASI to the NSO; "
   "CPI-IW to the Labour Bureau; WPI to the Office of the Economic Adviser; the Census to the Registrar General.",
   "Carry the current base years: CPI on 2024 from 12 February 2026, GDP on 2022-23 from 27 February 2026, IIP on 2022-23 "
   "from May 2026 — replacing 2012 and 2011-12 respectively.",
   "Know the two numbers from the second wing: ₹150 crore as the central sector project monitoring threshold, ₹5 crore a "
   "year as the MPLADS entitlement per Member of Parliament.")))

# ---------------------------------------------------------------- 13 quiz
SC.append(dict(kind="quiz", id="s12", title="Mastery test", mins=12,
  objective="Ten unseen questions, drawn 3 easy / 5 moderate / 2 hard.", setId="official_t1_mastery"))

LES = dict(
  id="officialt1", moduleId="official", topicId="official-t1",
  title="The Indian Statistical System: MoSPI, NSO and the NSC",
  breadcrumb="Official Statistics → Indian Statistical System → Institutions",
  engine="A", engineName="Institutions and official statistics — who produces the numbers, and under what authority",
  estMin=79, version="1.0", status="approved",
  provenance="Authored for this platform in October 2026. Institutional facts checked against MoSPI's own 'Know Your "
             "Ministry' document (February 2025), the PIB release on the 2026 base-year revisions, and the published "
             "accounts of the National Statistical Commission's constitution and composition. Figures that change with "
             "the incumbent are deliberately not stated.",
  objectives=[
    "Name MoSPI's two wings and say what each is responsible for.",
    "Place the NSS, the CSO and the 2019 merger into the NSO on a timeline, with the correct years.",
    "State how the NSC was created, who sits on it, and why non-statutory is the word that matters.",
    "Attach each major release — national accounts, IIP, CPI, CPI-IW, WPI, PLFS, the Census — to the body that produces it.",
    "Quote the current base years of GDP, CPI and IIP and the dates they changed.",
    "Decide which body a given task belongs to, including the tasks that fall outside MoSPI."],
  prereq=[
    dict(id="p1", name="Ministry, office, commission and institute",
         why="Nearly every trap in this topic is a sentence that swaps one of these four for another."),
    dict(id="p2", name="Statutory, constitutional and executive bodies",
         why="The most examined fact about the NSC is which of the three it is."),
    dict(id="p3", name="Base years and index numbers",
         why="The 2026 revision is the newest examinable material in the module, and it is stated in base years."),
    dict(id="p4", name="Census versus sample survey",
         why="The boundary between the Census and the NSS decides who conducts what, and it is tested directly.")],
  mastery={"minQ":10, "pass":80, "draw":10, "fmtMin":{"numeric":70,"multi":70},
    "diffMix":{"easy":3,"moderate":5,"hard":2}, "noHints":True, "retestDays":7,
    "note":"Platform settings, not an NTA rule. Ten drawn from a pool of twenty at 3 easy / 5 moderate / 2 hard; a retake "
         "draws again, holding the mix and pulling back items previously got wrong."},
  refs=[
    dict(title="Know Your Ministry — MoSPI", where="Sections 2.1–2.3, the two wings and their divisions",
         site="Ministry of Statistics and Programme Implementation",
         url="https://mospi.gov.in/sites/default/files/publication_reports/Know_Your_Ministry_MoSPI_27022025.pdf",
         type="Official ministry document", free=True, checked="2026-10-13",
         why="The authority for the ministry's structure. Read it for scene 3; it supersedes the older CSO/NSSO division "
             "lists that most coaching material still reproduces."),
    dict(title="Release of the new series of GDP, CPI and IIP", where="Press release, base-year revision dates",
         site="Press Information Bureau", url="https://www.pib.gov.in/PressReleseDetailm.aspx?PRID=2226269&reg=3&lang=2",
         type="Government press release", free=True, checked="2026-10-13",
         why="The primary source for the 2026 base years and release dates used in scene 8."),
    dict(title="National Statistical Commission", where="Constitution, composition and status",
         site="Drishti IAS", url="https://www.drishtiias.com/daily-news-analysis/national-statistical-commission-3",
         type="Current affairs reference", free=True, checked="2026-10-13",
         why="A compact statement of the NSC's composition and its non-statutory status, for scene 6.")],
  revision=dict(
    sheet=[
      "MoSPI: independent ministry 15 October 1999, merging the Departments of Statistics and of Programme Implementation.",
      "Two wings: Statistics (the NSO) and Programme Implementation.",
      "NSO's three sub-wings: Central Statistics, National Sample Survey, Data Governance — each under a Director General.",
      "First National Sample Survey 1950; CSO 1951; CSO and NSSO merged into the NSO on 23 May 2019.",
      "NSC: recommended by the Rangarajan review (reported 2001), resolution 1 June 2005, effective 2006, non-statutory.",
      "NSC composition: part-time chairperson + 4 part-time members + CEO of NITI Aayog ex-officio; CSI as Secretary.",
      "NSO compiles national accounts, IIP, CPI (R/U/C), PLFS, ASI and the NSS rounds.",
      "CPI-IW is the Labour Bureau's; WPI is the Office of the Economic Adviser's; the Census is the RGI's.",
      "Base years from 2026: CPI 2024 (12 Feb 2026), GDP 2022-23 (27 Feb 2026), IIP 2022-23 (May 2026).",
      "Replaced: CPI 2012, GDP and IIP 2011-12.",
      "Programme Implementation wing: IPMD monitors 11 infrastructure sectors and projects of ₹150 crore and above.",
      "MPLADS: ₹5 crore per MP per year, run through the eSAKSHI portal since April 2023.",
      "HCES 2022-23 released February 2024; the previous published round was 2011-12; the 2017-18 round was withheld.",
      "PLFS moved to monthly bulletins from January 2025; NSS rounds moved to tablet-based CAPI from the 80th round."],
    cards=[
      ["MoSPI formed", "15 October 1999, from the Departments of Statistics and Programme Implementation"],
      ["CSO + NSSO merged into NSO", "23 May 2019"],
      ["First National Sample Survey", "1950, on Mahalanobis's design"],
      ["Central Statistical Organisation set up", "1951"],
      ["NSC created by", "Government resolution of 1 June 2005, effective 2006 — non-statutory"],
      ["NSC composition", "Part-time chairperson + 4 part-time members + CEO NITI Aayog (ex-officio); CSI as Secretary"],
      ["Who conducts the Census", "Registrar General and Census Commissioner, Ministry of Home Affairs"],
      ["Who compiles CPI-IW", "Labour Bureau, Ministry of Labour and Employment"],
      ["New base years, 2026", "CPI 2024; GDP 2022-23; IIP 2022-23"],
      ["Project monitoring threshold", "Central sector projects of ₹150 crore and above"]],
    tricks=[
      dict(hook="Ministry decides, Office produces, Commission advises",
           why="MoSPI / NSO / NSC in one line. Any option that moves a verb across those three bodies is wrong."),
      dict(hook="Survey before accounts: 1950 then 1951",
           why="The NSS came first and the CSO second — the reverse order is the commonest date error in this topic."),
      dict(hook="No Act, no authority",
           why="The NSC was made by resolution, so it recommends and cannot compel. One phrase covers half the questions."),
      dict(hook="Three indices, three owners",
           why="CPI to the NSO, CPI-IW to the Labour Bureau, WPI to the Economic Adviser.")],
    shortcuts=[
      "The five institutional dates end in 0, 1, 9 or 5: NSS 1950, CSO 1951, MoSPI 1999, NSC resolution 2005, merger 2019.",
      "If a statement says the NSC 'directs', 'orders' or 'mandates', it is false by construction.",
      "If a statement puts the Census inside MoSPI, it is false.",
      "The 2026 base years are 2024 for prices and 2022-23 for the two quantity series."],
    remember=[
      "23 May 2019 — the CSO and NSSO became the NSO. If one date survives to the exam hall, make it this one.",
      "The NSC is non-statutory. More marks turn on that one word than on any other fact in the module."],
    traps=[
      "Calling the NSC statutory or constitutional.",
      "Attributing the Census to MoSPI or to the NSO.",
      "Reversing 1950 and 1951.",
      "Giving CPI-IW to the NSO.",
      "Quoting the old base years after the February 2026 revision."]),
  traps=[
    "The NSC is non-statutory: created by resolution, not by an Act, so it recommends and cannot compel.",
    "The Census belongs to the Registrar General under the Ministry of Home Affairs, not to MoSPI.",
    "The first National Sample Survey (1950) preceded the Central Statistical Organisation (1951).",
    "CPI-IW is the Labour Bureau's and the WPI is the Office of the Economic Adviser's; only CPI R/U/C is the NSO's.",
    "The NSO is a wing of MoSPI, not a ministry in its own right.",
    "After February 2026 the CPI base is 2024 and GDP and IIP are on 2022-23; the old 2011-12 and 2012 bases are superseded.",
    "MoSPI's second wing is examinable: ₹150 crore project threshold, ₹5 crore MPLADS entitlement."],
  scenes=SC)

json.dump(LES, io.open("seed/lesson_10a1.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
k = {}
for s in SC: k[s["kind"]] = k.get(s["kind"], 0) + 1
print("lesson 10A.1 written: %d scenes %s" % (len(SC), k))
print("  flow diagrams: %d   scenarios: %d   est %d min" %
      (len([s for s in SC if s.get("flow")]), len([s for s in SC if s.get("scenario")]), LES["estMin"]))
print("  revision: %d sheet lines, %d cards, %d tricks, %d shortcuts, %d remember" %
      (len(LES["revision"]["sheet"]), len(LES["revision"]["cards"]), len(LES["revision"]["tricks"]),
       len(LES["revision"]["shortcuts"]), len(LES["revision"]["remember"])))

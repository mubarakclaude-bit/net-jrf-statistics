#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pe2-t9: therapeutic modalities, massage, rehabilitation. Numbers: verify_pe2.py."""
import sys; sys.path.insert(0, "tools"); from lesson_lib import *

foundation("What healing tissue needs", "Check the course of healing before choosing a treatment.",
 ("A player twists an ankle and it swells within minutes. Should a hot pack go on at once?", "What would more blood flow do to the swelling?"),
 ["After an injury the body repairs itself. Treatments such as cold, heat, electricity and massage can ease pain and prepare tissue for movement. They do not replace the repair, and they do not replace exercise.",
  "Many of these methods became popular before they were well tested. Some have good evidence for short relief of pain, and little for faster healing. In this lesson you learn what each one is, how it is thought to work, when it is used and, above all, when it must not be used."],
 [("What are the three stages of healing?", "Inflammation, repair and remodelling.",
   ["In the first days the area is hot, red, swollen and painful. This is inflammation, which clears damaged tissue. For the next days to weeks new tissue is laid down: repair.", "Remodelling follows for weeks to months. The new fibres become stronger and line up along the direction in which they are loaded."]),
  ("What is the difference between acute and chronic?", "Acute is recent and sudden. Chronic has lasted long.",
   ["A sprain that happened an hour ago is acute. A tendon that has ached for four months is chronic.", "The word acute describes time, not how bad it is. The difference guides the choice between cold and heat."]),
  ("What do vasoconstriction and vasodilation mean?", "Narrowing and widening of blood vessels.",
   ["Cold narrows vessels near the skin, so less blood flows. Heat widens them, so more blood flows and the skin turns pink.", "More flow brings warmth and nutrients, but in a fresh injury it can add to swelling."]),
  ("What is a contraindication?", "A reason why a treatment must not be given.",
   ["It is a warning attached to a person or a body part. For example, a hot pack on skin that cannot feel heat may cause a burn, because the person gives no warning.", "In exams and in practice, contraindications matter as much as effects."])])

theory("Cold and heat", "Compare cryotherapy and thermotherapy.",
 ("A stiff, long-standing backache and an ankle sprained ten minutes ago: which one gets cold and which one heat?", "Use the stage of the injury."),
 [("def", "Cryotherapy", "Treatment with cold: ice pack, ice massage, cold bath, cooling spray. It lowers skin temperature, slows nerve signals, eases pain and muscle spasm, and lowers the use of oxygen by cells."),
  ("step", "How to apply cold", "About 10 to 20 minutes, with a cloth between ice and skin. The usual order of feelings is cold, burning, aching, numbness."),
  ("def", "Thermotherapy", "Treatment with heat: hot pack, paraffin wax bath, whirlpool, infrared lamp, and the deep heat of diathermy. It widens vessels, relaxes muscle, eases pain and makes connective tissue easier to stretch."),
  ("def", "Superficial and deep heat", "Hot packs, wax and infrared warm the skin and a centimetre or two below it. Short-wave and microwave diathermy and ultrasound can warm deeper tissue."),
  ("def", "Contrast bath", "Warm and cold water by turns. It is used after the first stage of injury for stiffness and swelling. The evidence for faster healing is weak."),
  ("trap", "No heat on a fresh injury", "In the first 48 to 72 hours heat and hard massage can add to bleeding and swelling.")],
 table=("Cold and heat side by side.", ["Point", "Cold", "Heat"], [["Vessels", "narrow", "widen"], ["Nerve signals", "slower", "faster"], ["Use of oxygen by cells", "lower", "higher"], ["Stiffness of tissue", "more", "less"], ["Best time", "fresh injury", "after the first days; long-standing stiffness"], ["Do not use with", "Raynaud's phenomenon, cold allergy, poor circulation, numb skin", "fresh injury, bleeding, fever or infection, numb skin, over a cancer"]]), mins=9)

intuition("The gate that closes on pain", "See why rubbing or tingling can ease pain.",
 ("You bump your elbow and rub it at once. Why does rubbing help?", "Two kinds of signal compete to enter the spinal cord."),
 ["Picture a narrow gate at the entrance of the spinal cord. Pain messages arrive on thin, slow fibres. Touch and vibration arrive on thick, fast fibres.",
  "When many touch messages crowd in, small cells at the gate turn down the pain messages. The injury has not changed, but less pain gets through. This is the gate control theory of Melzack and Wall, published in 1965.",
  "Rubbing uses it, and so does TENS, a small device that sends a tingling current through pads on the skin. The body also has its own pain-relieving substances, the endorphins, which strong stimulation can release."],
 flow=flow("How TENS may ease pain", "Chain: tingling current, thick touch fibres active, gate cells in the spinal cord active, fewer pain signals pass, less pain is felt.", ["Tingling current", "Thick touch fibres active", "Gate cells in the cord", "Fewer pain signals pass", "Less pain felt"], "The chain ends in less pain, not in repaired tissue."),
 scenario=scen("Ten minutes that change the week", "First aid at an inter-college volleyball match",
  ["A volleyball blocker lands on another player's foot and rolls her ankle inward. She can take four steps, with pain. The outer side begins to swell. A senior player brings a hot-water bag and offers a firm massage with oil, because it helped his old knee.",
   "The physical education teacher politely stops him. She checks that there is no pain when she presses on the bone, as such pain could mean a fracture. Then she wraps the ankle in an elastic bandage, lays a thin cloth and a bag of ice on it for fifteen minutes, and raises the foot on a chair. She tells the player to keep off the court, to watch for numb or blue toes, and to see a doctor if she cannot bear weight the next day. Three days later, gentle movement begins."],
  "Why were heat and massage wrong at that moment, and what does the raised, wrapped foot achieve?", "Both can increase blood flow and bleeding into fresh damage. Compression and elevation limit the swelling."))

theory("Electricity, sound and other machines", "Name each modality, its energy and its main use.",
 ("Ultrasound at 1 MHz and at 3 MHz: which one reaches deeper?", "High notes are absorbed sooner than low ones."),
 [("def", "TENS", "Transcutaneous electrical nerve stimulation. Pads on the skin pass a weak current that stimulates nerves. Its use is relief of pain."),
  ("def", "NMES", "Neuromuscular electrical stimulation. A stronger current makes a muscle contract. It slows loss of muscle when a person cannot contract it well, for example after knee surgery."),
  ("def", "Interferential current", "Two medium-frequency currents cross in the tissue and produce a low-frequency effect there. It is used for pain."),
  ("def", "Therapeutic ultrasound", "Sound waves above the range of hearing. At 1 MHz they reach deeper, very roughly 3 to 5 cm. At 3 MHz they are absorbed sooner, very roughly in the first 1 to 2 cm. A gel is needed because air blocks the sound. The head must be kept moving."),
  ("def", "Diathermy", "Heating of deep tissue by electromagnetic energy. Short-wave diathermy commonly uses 27.12 MHz. Microwave diathermy uses much higher frequencies. Never use it with a pacemaker or over metal."),
  ("def", "Iontophoresis and phonophoresis", "Both drive a medicine through the skin. Iontophoresis uses a direct current. Phonophoresis uses ultrasound."),
  ("step", "Shared warnings", "Do not use electrical treatment with a pacemaker, over the front of the neck, or over the belly in pregnancy. Do not use ultrasound over the eyes, over a cancer, or over a pregnant womb. These machines are for trained therapists.")],
 table=("The modalities by the energy they use.", ["Modality", "Energy", "Main use"], [["TENS", "low-frequency current", "pain relief"], ["NMES", "low-frequency current", "muscle contraction"], ["Ultrasound", "sound waves", "deep warmth, soft tissue"], ["Short-wave diathermy", "electromagnetic waves", "deep heat"], ["Infrared lamp", "infrared rays", "surface heat"], ["Wax bath", "conduction of heat", "stiff hands and feet"]]), mins=9)

recall("Pause and recall", "Fix the names before massage.",
 [("Give the order of feelings under ice.", "Cold, burning, aching, numbness."), ("Which theory explains pain relief by TENS?", "The gate control theory."), ("Which ultrasound frequency reaches deeper?", "1 MHz."), ("What does iontophoresis use?", "A direct current, to carry medicine through the skin."), ("Name one contraindication to electrical treatment.", "A pacemaker.")])

theory("Massage: the five classic strokes", "Tell the strokes apart, and know when not to massage.",
 ("Which stroke begins and ends most massages?", "It must be light and spread the oil."),
 [("step", "Effleurage: stroking", "Long, smooth, gliding strokes, usually toward the heart. It begins and ends the massage, spreads oil, and lets the therapist feel the tissue."),
  ("step", "Petrissage: kneading", "The muscle is lifted, squeezed, rolled or wrung. It works on the bulk of the muscle."),
  ("step", "Friction", "Small, deep movements, circular or across the fibres, with thumb or fingertips. It is used on small areas such as scars and tendons."),
  ("step", "Tapotement: striking", "Quick, light blows with relaxed hands: hacking with the edge of the hand, cupping, clapping. It stimulates and is used before activity."),
  ("step", "Vibration", "A fine trembling made by the hand or a machine, passed on to the tissue."),
  ("note", "What massage does", "It can make people feel relaxed and less sore, and may improve the range of movement for a short time. It does not noticeably speed the removal of lactate; light exercise does that better. Evidence that it improves performance is weak."),
  ("trap", "When not to massage", "Fresh injury with bleeding, fracture, skin infection or open wound, fever, a suspected blood clot in a vein, over a cancer. A hot, swollen, painful calf may be a clot: do not rub it, send the person to a doctor at once.")], mins=8)

recall("Match the hand to the name", "Turn the descriptions into names quickly.",
 [("Lifting and squeezing the calf muscle", "Petrissage."), ("Quick chops with the edge of relaxed hands", "Hacking, a kind of tapotement."), ("Long, light strokes toward the heart", "Effleurage."), ("Deep thumb circles on a scar", "Friction."), ("A fine tremble passed through the hand", "Vibration.")])

theory("Rehabilitation: a ladder, not a date", "Order the stages of return to sport.",
 ("An athlete is free of pain two weeks after a hamstring strain. Is he ready to sprint?", "What else must come back besides comfort?"),
 [("def", "Rehabilitation", "A planned process that helps a person regain function and independence after injury or illness, and lowers the chance of a new injury."),
  ("step", "Stage 1: protect", "Limit pain and swelling. Protect the part, but avoid long complete rest. Keep the rest of the body fit."),
  ("step", "Stage 2: movement", "Bring back the range of motion. Passive movement comes first, where another person or a machine moves the joint. Then come assisted movement and active movement."),
  ("step", "Stage 3: strength", "Isometric work first, as it moves no joint. Then isotonic work with increasing load, and work at speed."),
  ("step", "Stage 4: balance and joint sense", "Proprioception is the sense of joint position. Train it on one leg, then on an unstable surface, then with a ball."),
  ("step", "Stage 5: sport", "Running, turning, jumping, contact, full training, match. Move up when a stage causes no pain or swelling, not because a date has come."),
  ("note", "The team", "The doctor, physiotherapist, coach and athlete decide together. Fear of a new injury is common and deserves as much care as strength.")],
 visuals=[steps("ladder", "Five steps back to sport", "Five steps in order: protect, movement, strength, balance and joint sense, sport.", [("Protect", "Pain and swelling go down.", None), ("Movement", "Full range without pain.", None), ("Strength", "Close to the other side.", None), ("Balance and joint sense", "Steady on one leg, then with a ball.", None), ("Sport", "From running to a match.", None)], at=0)],
 table=("Common tests before full return. Exact limits are set by the treating team.", ["Question", "Example of a test"], [["Is movement full?", "same range as the other side"], ["Is strength back?", "about 90% or more of the other side"], ["Is control back?", "hop and land on one leg"], ["Is the player ready in mind?", "trains without holding back"]]), mins=9)

completion("Your turn: compare the two legs", "Calculate a strength ratio used in rehabilitation.",
 "Eight weeks after an injury a player's leg extension strength is 126 newton metres on the injured side and 150 on the healthy side.",
 [("Divide injured by healthy.", "126 ÷ 150 =", "0.84", ["84%", "0,84"], "The healthy side is the base.", "The injured leg has 84% of the strength of the other."), ("Find 90% of the healthy side.", "0.90 × 150 =", "135", ["135 newton metres"], "Take nine tenths.", "This is a common target before full return."), ("How much is still missing?", "135 − 126 =", "9", ["9 newton metres"], "Take the present value from the target.", "He should go on with strength work and not return to matches yet.")],
 "A ratio near 90% is one sign among several. The healthy leg may itself have weakened during the lay-off, which makes the ratio look better than it is.")

guided("On your own: choose the modality", "Pick a treatment from the situation.",
 "Choose a suitable method and give one warning for each: (a) an ankle sprained 15 minutes ago, (b) stiff fingers from old joint wear on a cold morning, (c) a thigh muscle that hardly contracts two weeks after knee surgery.",
 ["Place each case in its stage of healing.", "For (c) ask which current makes a muscle contract.", "Then ask who must not get that treatment."],
 "(a) Cold pack for 10 to 20 minutes with compression and elevation; protect the skin with a cloth. (b) Wax bath or warm water; test that the skin can feel heat. (c) NMES beside active exercise, by a therapist; not with a pacemaker.",
 "In each case the treatment prepares the way for movement. None of them is the whole plan.",
 [("(a)", "fresh injury → cold"), ("(b)", "long-standing stiffness → heat"), ("(c)", "weak contraction → NMES + exercise")],
 scenario=scen("Back too soon", "A hamstring strain in the football season",
  ["A winger strains a hamstring in September. He receives ultrasound, hot packs and massage every day for two weeks. The pain has gone, everyone is pleased, and he plays the next match. After twenty minutes, as he sprints for a long ball, the same muscle tears again, worse than before.",
   "The physiotherapist looks at the record. No one had measured his strength, and he had not sprinted in training since the injury. This time she plans it as a ladder. He starts with isometric holds, moves to slow lowering exercises in which the muscle lengthens under load, and then to running at half, three quarters and full speed. He plays again after seven weeks, once his strength is within a tenth of the other side and he has completed several full-speed sessions without pain. He goes through the rest of the season without a new strain."],
  "What did the first plan leave out?", "Active loading. Heat, ultrasound and massage eased the pain, but strength, eccentric control and sprinting speed had not been rebuilt or tested."))

trapcheck("Catch the usual slips on treatment.",
 [("Heat is the right first treatment for an ankle sprained five minutes ago.", False, "Heat widens vessels and can add to swelling. Use protection, compression, elevation and cold."),
  ("Ultrasound at 3 MHz reaches deeper than at 1 MHz.", False, "Higher frequency is absorbed sooner, so 3 MHz acts nearer the surface."),
  ("Petrissage means kneading.", True, "The muscle is lifted, squeezed and rolled."),
  ("Phonophoresis uses ultrasound to carry medicine through the skin.", True, "Iontophoresis uses a direct current for the same purpose."),
  ("Massage is the best way to clear lactate after a race.", False, "Light exercise clears it better, because working muscle burns it."),
  ("A pacemaker is a contraindication to short-wave diathermy.", True, "The field can disturb the device or heat its wires.")])

guided("A new case: the painful calf", "Transfer the warnings to a decision.",
 "The day after a 14-hour bus journey an athlete asks for a massage. One calf is swollen, warm and tender. There was no kick or strain. What do you do?",
 ["List the signs: one-sided, swollen, warm, after long sitting.", "Which condition in a vein fits them?", "Is there any stroke that would be safe?"],
 "Do not massage, stretch or heat it. A blood clot in a deep vein is possible. Send the athlete to a doctor the same day. If there is chest pain or breathlessness as well, call an ambulance.",
 "A clot that breaks loose can travel to the lungs. Being wrong on the side of caution costs an afternoon.",
 [("Signs.", "one calf + swelling + warmth + long sitting → possible clot"), ("Action.", "no massage → doctor today")])

summary(["Match cold and heat with the stage of an injury.", "Name TENS, NMES, ultrasound, diathermy, iontophoresis and phonophoresis and their uses.", "Explain pain relief with the gate control theory.", "Tell the five massage strokes apart and give their warnings.", "Put the stages of rehabilitation in order.", "Say when each method must not be used."])

one("easy", "Treatment with cold is called:", "Cryotherapy", ["Thermotherapy | This is treatment with heat.", "Hydrotherapy | This is treatment with water, warm or cold.", "Electrotherapy | This is treatment with electric current."], "The Greek word kryos means icy cold.")
one("easy", "The massage stroke that uses long, smooth gliding movements is:", "Effleurage", ["Petrissage | This is kneading.", "Tapotement | This is quick striking.", "Friction | This is small and deep."], "It opens and closes most massages and usually runs toward the heart.")
match("easy", "Match each massage stroke in List I with its description in List II.", [("Petrissage", "Kneading and squeezing"), ("Tapotement", "Quick light blows"), ("Friction", "Small deep circles"), ("Vibration", "Fine trembling")], "Picture the hand: it squeezes, chops, circles or trembles.")
one("easy", "TENS is used mainly to:", "Relieve pain", ["Heat deep joints | This is the work of diathermy.", "Heal broken bones | TENS is not used for this.", "Measure muscle strength | It is a treatment, not a test."], "Its tingling current stimulates touch fibres, which can turn down pain signals in the spinal cord.")
order("easy", "Arrange the feelings under an ice pack in their usual order.", ["Cold", "Burning", "Aching", "Numbness"], "When the skin is numb, it is time to stop. Longer cooling risks harm to skin and nerves.")
one("easy", "In the first hours after a sprain, which of these should be avoided?", "Hot pack", ["Elevation | It helps limit swelling.", "Compression bandage | It helps limit swelling.", "Protection from further load | It prevents more damage."], "Heat widens vessels, and this can increase bleeding and swelling.")
match("moderate", "Match each modality in List I with what it uses in List II.", [("Iontophoresis", "Direct current to carry medicine"), ("Phonophoresis", "Ultrasound to carry medicine"), ("Short-wave diathermy", "Electromagnetic waves"), ("Paraffin bath", "Melted wax")], "Ionto for ions and current, phono for sound.")
one("moderate", "The theory that touch signals can block pain signals in the spinal cord is the:", "Gate control theory", ["Sliding filament theory | This explains muscle contraction.", "Size principle | This explains the order in which motor units are used.", "All-or-none law | This describes the action of a nerve or muscle fibre."], "Melzack and Wall proposed it in 1965. It helps to explain rubbing and TENS.")
order("moderate", "Arrange these stages of rehabilitation in their usual order.", ["Control of pain and swelling", "Range of motion", "Strength", "Sport-specific training"], "Each stage prepares the next. Strength work through a stiff joint, or sprinting without strength, invites a new injury.")
one("moderate", "A coupling gel is used with ultrasound because:", "Air between the head and the skin blocks the sound", ["The gel makes the heat | The heat comes from sound absorbed in tissue.", "The gel carries electric current | No current enters the body.", "The skin must be kept cold | Cooling is not its purpose."], "Sound is almost wholly reflected where it meets air. The gel removes the air.")
multi("moderate", "Consider these statements about cold treatment.", [("It slows nerve signals.", True, "This is part of its effect on pain."), ("It narrows blood vessels near the skin.", True, "Less blood reaches the area."), ("It should be used for people with Raynaud's phenomenon.", False, "Their vessels close too strongly in cold, so it is a contraindication."), ("A usual time is 10 to 20 minutes.", True, "Longer use can harm skin and nerves.")], "Useful for a fresh injury, for a short time, and not for everyone.")
one("moderate", "A muscle hardly contracts after knee surgery. Which treatment is aimed directly at this?", "Neuromuscular electrical stimulation", ["TENS | It targets pain, not contraction.", "Infrared lamp | It warms the surface.", "Effleurage | It relaxes and does not make muscle contract."], "The current makes the muscle contract, which slows its wasting. It works best beside active exercise.")
one("moderate", "Tapotement is most often used:", "To stimulate muscles before activity", ["On a fresh injury | Striking would do more harm.", "Over a fracture | Massage is ruled out there.", "To bring about deep sleep | Slow, gentle strokes suit this better."], "Quick, light blows stimulate. Slow, long strokes calm.")
order("moderate", "Arrange these movements from the least to the greatest effort by the injured athlete.", ["Passive movement", "Assisted active movement", "Active movement", "Active movement against resistance"], "First another person moves the limb, then helps, then lets go, and at last a load is added.")
one("moderate", "Which finding is a reason not to massage a leg at all, and to send the person to a doctor?", "One warm, swollen, tender calf after a long journey", ["General tiredness in both legs after a run | Gentle massage is usually fine.", "Mild soreness two days after new exercise | Gentle massage may ease it.", "Dry skin | A lotion would help."], "These signs may mean a clot in a deep vein. Rubbing could loosen it.")
match("moderate", "Match each condition in List I with the treatment it rules out in List II.", [("Raynaud's phenomenon", "Ice pack"), ("Pacemaker", "Diathermy and electrical stimulation"), ("Injury ten minutes old", "Hot pack"), ("Suspected clot in a deep vein", "Massage")], "Ask how the treatment could make each condition worse.")
one("hard", "Pain has gone two weeks after a hamstring strain. What best shows readiness to sprint in a match?", "Near-equal strength and repeated full-speed sprints without pain", ["No pain while walking | Walking loads the hamstrings lightly.", "Two weeks of daily ultrasound | A treatment is not a test.", "The calendar date | Tissue heals at different speeds."], "Return depends on what the athlete can do. The last tests should look like the sport itself.")
num("hard", "The injured leg produces 112 newton metres and the healthy leg 140. How many more newton metres are needed to reach 90% of the healthy side?", "14", ["28 | This is the gap to 100%.", "12.6 | This is 90% of 14, not the gap to the target.", "11.2 | This is 10% of the present strength."], "0.90 × 140 = 126, and 126 − 112 = 14. At present the leg has 80% of the strength of the other.", "The answer must be smaller than the full gap of 28.")
multi("hard", "Which statements about ultrasound and diathermy are correct?", [("At 1 MHz ultrasound reaches deeper than at 3 MHz.", True, "Lower frequency is absorbed more slowly."), ("The ultrasound head should be kept moving.", True, "A still head can overheat one spot."), ("Diathermy is safe over a metal implant.", False, "Metal can become very hot in the field."), ("Both can warm tissue below the reach of a hot pack.", True, "This is why they are called deep heat.")], "Frequency sets the depth, movement spreads the energy, and metal must stay out of the field.")
order("hard", "Arrange these exercises for an ankle after a sprain, earliest first.", ["Gentle ankle circles without load", "Heel raises on both feet", "Standing on one leg on a cushion", "Jumping and cutting with a ball"], "Movement, then strength, then balance and joint sense, then the demands of the sport.")

finish("pe2-t9", title="Therapeutic modalities, massage and rehabilitation", area="rehabilitation", engine="A",
 engineName="Stage of healing first, then the effect you want, then who must not have it",
 objectives=["Choose between cold and heat", "Identify electrical, sound and deep-heat modalities", "Name the massage strokes", "Order the stages of rehabilitation", "State the main contraindications"],
 prereq=[("Stages of healing", "They decide the treatment"), ("Blood vessels", "Cold narrows and heat widens them"), ("Sensory nerves", "They explain pain relief"), ("Types of contraction", "Strength work follows an order")],
 traps=["Heat on a fresh injury", "Reversing the depths of 1 and 3 MHz", "Confusing iontophoresis with phonophoresis", "Massaging a possible clot", "Returning to sport because pain has gone"],
 sheet=["Fresh injury: protect, compress, elevate, cold 10 to 20 minutes.", "Cold: vessels narrow, nerves slow. Heat: vessels widen, tissue stretches.", "Ice feelings: cold, burning, aching, numbness.", "TENS for pain, NMES for contraction.", "Ultrasound: 1 MHz deeper, 3 MHz nearer the surface; gel, moving head.", "Short-wave diathermy: 27.12 MHz; no metal, no pacemaker.", "Iontophoresis: current. Phonophoresis: ultrasound.", "Massage: effleurage, petrissage, friction, tapotement, vibration.", "No massage: fresh injury, fracture, infection, possible clot, over a cancer.", "Ladder: protect, movement, strength, balance, sport."],
 cards=[("Effleurage", "Stroking"), ("Petrissage", "Kneading"), ("Tapotement", "Striking"), ("Gate control theory", "Touch signals turn down pain signals in the spinal cord"), ("Deeper ultrasound", "1 MHz"), ("Iontophoresis", "Medicine carried by direct current"), ("Raynaud's phenomenon", "Rules out cold treatment"), ("Proprioception", "Sense of joint position")],
 tricks=["Ionto for ions, phono for sound.", "Low note, long reach: 1 MHz goes deeper.", "Cold first, warm later, moving always."],
 shortcuts=["Fresh → cold; old and stiff → heat", "Passive → assisted → active → resisted", "Injured ÷ healthy ≥ 0.90 before full return"],
 remember=["Modalities ease pain; exercise rebuilds function.", "Know who must not have a treatment before you give it."],
 howto="Short of time? Do sections 2, 4, 6 and 8, the six statements and the test. The types of contraction are in topic 2.3 and recovery in 2.6. Machines in this lesson are for trained therapists. The lesson does not replace medical advice.",
 refs=[ref("Rehabilitation", "Fact sheet", "World Health Organization", "https://www.who.int/news-room/fact-sheets/detail/rehabilitation", "Free fact sheet", True, "Meaning and aims of rehabilitation"), ref("Massage Therapy: What You Need To Know", "Web page", "National Center for Complementary and Integrative Health, USA", "https://www.nccih.nih.gov/health/massage-therapy-what-you-need-to-know", "Free health information", True, "What the evidence shows, and safety"), openstax("14.1: Sensory Perception", "14-1-sensory-perception", "Receptors for touch, pain and joint position"), openstax("10.4: Nervous System Control of Muscle Tension", "10-4-nervous-system-control-of-muscle-tension", "Isometric and isotonic contractions in strength work")],
 provenance="Written December 2026 in original words. Numbers computed in verify_pe2.py (strength ratios). Depths of ultrasound and times of cold treatment are approximate textbook values; the unit book's machine settings that could not be confirmed were left out. Exam reference: July 2018, question 22. The unit book was used for coverage only.")

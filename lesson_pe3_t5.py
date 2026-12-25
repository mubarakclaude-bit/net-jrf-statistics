#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pe3-t5: linear and angular kinematics and kinetics. Numbers: verify_pe3.py."""
import sys; sys.path.insert(0, "tools"); from lesson_lib import *
from math import exp

foundation("Describing and explaining", "Check the ideas behind the four long words in the title.",
 ("A coach says “your hip speed was 9 metres per second”. Does this describe the movement or explain it?", "Is any force mentioned?"),
 ["Kinematics describes motion: how far, how fast, in which direction. Kinetics explains it: which forces and turning effects cause it. Linear means along a line. Angular means around an axis.",
  "This gives four boxes. Every quantity in this lesson belongs in one of them, and every linear quantity has an angular partner. Learn the pairs and you have half as much to remember."],
 [("What is the difference between a scalar and a vector?", "A scalar has size only, a vector has size and direction.",
   ["Mass, time, distance, speed, work and energy are scalars. Displacement, velocity, acceleration, force and momentum are vectors.", "Adding scalars is simple addition. For vectors the direction matters: 3 steps east and 3 steps west make 6 steps of distance and no displacement."]),
  ("What is a radian?", "The angle at which the arc is as long as the radius. It is about 57.3°.",
   ["A full circle is 2π radians, which is 6.28 radians or 360°. Half a circle is π radians.", "Radians are used because they make the link between turning and moving simple: arc length = radius × angle in radians."]),
  ("What does F = m × a say?", "The net force on a body equals its mass times its acceleration.",
   ["This is Newton's second law for motion along a line. More mass needs more force for the same acceleration.", "For turning motion there is a law of the same form. Torque takes the place of force, and moment of inertia takes the place of mass."]),
  ("What is work in mechanics?", "Force times the distance moved in the direction of the force. The unit is the joule.",
   ["Lifting a 10 kg bag by 1 metre needs 98 joules of work. Holding it still does no mechanical work, though the muscles use energy.", "Power is work divided by time. Its unit is the watt, one joule per second."])])

intuition("Marching in a wheel", "See why the end of a long lever moves fast.",
 ("Ten children hold hands in a line and turn around the first one, like the hand of a clock. Who has to run?", "All of them finish the turn at the same time."),
 ["Children hold hands in a line and turn like the hand of a clock. The child at the centre turns on the spot. The one at the end runs a wide circle in the same time. Every child turns through the same angle in each second, so the angular speed is equal for all. The speed along the ground is not equal: it grows with the distance from the centre.",
  "This is the secret of rackets, bats, clubs and long arms. A longer radius gives the striking end more speed for the same rate of turning.",
  "There is a price. A long line is harder to start and to stop. When the children move in towards the centre, the line whips round easily. How hard a body is to turn depends on its mass and, even more, on how far out that mass lies."],
 visuals=[compare("pairs", "Linear and angular partners", "Two columns: displacement, velocity, acceleration, mass, force and momentum beside angle, angular velocity, angular acceleration, moment of inertia, torque and angular momentum.", [("Linear", "ac", ["Displacement, m", "Velocity, m/s", "Mass, kg", "Force, N", "Momentum = m × v"]), ("Angular", "ok", ["Angle, rad", "Angular velocity, rad/s", "Moment of inertia, kg m²", "Torque, N m", "Angular momentum = I × ω"])], at=2, caption="Read across. Each angular quantity plays the same part in turning that its partner plays in moving along a line.")],
 scenario=scen("The ice show", "The spin that speeds up by itself",
  ["At an ice show a skater begins a spin with the arms stretched wide and one leg out. She turns slowly, about two turns in each second. Then she draws her arms and leg in. The spin becomes a blur. A boy in the audience asks his mother who pushed her.",
   "Nobody did. She had a certain amount of angular momentum when she left the last push of the skate, and the ice took away very little. With the arms out her mass lay far from the axis. When she pulled it in, it became easier to turn, and the same angular momentum had to appear as faster rotation. To stop she opens out again, slows, and digs in the edge of the blade. The boy tries it at home on an office chair with a book in each hand, and it works."],
  "What stayed the same during the spin and what changed?", "The angular momentum stayed nearly the same. The moment of inertia went down and the angular velocity went up."))

theory("Linear kinematics", "Use distance, displacement, speed, velocity and acceleration correctly.",
 ("A runner completes one lap of a 400 metre track in 50 seconds. What is the average velocity?", "Where does the runner finish?"),
 [("def", "Distance and displacement", "Distance is the length of the path. Displacement is the straight line from start to finish, with its direction. For one full lap the distance is 400 m and the displacement is zero."),
  ("formula", "Speed, velocity, acceleration", "average speed = distance ÷ time\naverage velocity = displacement ÷ time\nacceleration = change of velocity ÷ time"),
  ("step", "Average and instantaneous", "A 100 metre race run in 10 s has an average speed of 10 m/s. The greatest speed at one instant is higher, near 12 m/s for the best men, because the start is slow."),
  ("step", "Kinds of motion", "Linear motion is rectilinear along a straight line, or curvilinear along a curve. Angular motion is around an axis. Most human movement is general motion, a mixture: the legs of a cyclist turn while the trunk moves along the road."),
  ("step", "Speed in running", "speed = stride length × stride frequency. Over longer races stride length changes more with pace. Near top speed frequency becomes the limit."),
  ("trap", "Constant speed may still be acceleration", "On the bend a runner may hold 10 m/s, but the direction changes at every moment. The velocity changes, so there is acceleration towards the centre of the bend.")],
 visuals=[chart("sprint", "line", "Speed in the first seconds of a sprint", "Line chart of a model sprinter: speed rises from 0 to 5.9 metres per second after 1 second, 8.6 after 2 seconds and 10.8 after 5 seconds, then levels off near 11.", [i / 2 for i in range(0, 15)], [series("model sprinter", [11 * (1 - exp(-(i / 2) / 1.3)) for i in range(0, 15)])], at=2, xlab="time (s)", ylab="speed (m/s)", ymin=0, ymax=12, caption="A simple model, not a measured race. Acceleration is the steepness of the curve: greatest at the start and almost zero after five seconds. In real races speed drops a little near the end.")], mins=9)

theory("Angular kinematics", "Link turning speed with speed along the path.",
 ("Two batters swing at the same angular speed. One uses a longer bat. Who hits the ball with a faster bat end?", "Think of the line of children."),
 [("def", "Angular displacement, velocity, acceleration", "The angle turned through, the angle turned in each second, and the change of angular velocity in each second. All parts of a rigid body share the same values."),
  ("formula", "From turning to moving", "v = r × ω\nv is the speed along the circle, r the distance from the axis and ω the angular velocity in radians per second. Use radians here, never degrees."),
  ("step", "Longer is faster, if you can still swing it", "At 30 rad/s a point 0.9 m from the axis moves at 27 m/s, and a point 1.1 m away at 33 m/s. A bat that is too long or heavy turns more slowly and loses the advantage."),
  ("step", "Release", "A hammer or discus leaves along the tangent, a straight line at right angles to the radius. No force throws it outward."),
  ("formula", "Acceleration towards the centre", "centripetal acceleration = v² ÷ r = r × ω²\nIt points to the centre. The force that causes it is called centripetal force: m × v² ÷ r.")], mins=7)

worked("The pull of the hammer", "Join linear and angular quantities.",
 ("Guess first: is the pull on a hammer thrower's hands nearer to 70, 700 or 3000 newtons?", "The hammer itself weighs about 71 N."),
 "A 7.26 kg hammer moves in a circle of radius 1.8 m and has a speed of 28 m/s just before release. Find its angular velocity and the force needed to hold it in the circle.",
 [("Write the link between the two speeds.", "ω = v ÷ r", "Divide the linear speed by the radius."), ("Put in the numbers.", "28 ÷ 1.8 = 15.6 rad/s", "This is about two and a half turns in a second."), ("Square the speed.", "28 × 28 = 784", "The force grows with the square of the speed."), ("Find the centripetal force.", "7.26 × 784 ÷ 1.8 = 3162 N", "Mass times speed squared, divided by the radius."), ("Compare with the weight of the hammer.", "3162 ÷ (7.26 × 9.8) = 44", "The hands hold a pull of 44 times the weight of the hammer.")],
 "The thrower leans back to balance this pull. If the grip is lost, the hammer flies off along the tangent, not straight outward.")

recall("Pause and recall", "Fix the pairs before the forces.",
 [("Displacement after one full lap of a track?", "Zero."), ("What is the angular partner of mass?", "Moment of inertia."), ("How many degrees are in one radian?", "About 57.3."), ("In which direction does a hammer fly after release?", "Along the tangent to its circle."), ("What does kinematics leave out?", "Forces. It only describes the motion.")])

theory("Angular kinetics: what makes bodies turn", "Explain torque, couple, moment of inertia and angular momentum.",
 ("You push a door near its hinges and then near its handle. Why does the second push work better?", "The force is the same."),
 [("formula", "Torque", "torque = force × perpendicular distance from the axis\nIt is also called moment of force. The unit is N m. A force whose line passes through the axis turns nothing."),
  ("def", "Eccentric force", "A force whose line does not pass through the centre of gravity of a free body. It moves the body and also turns it. A football struck off its centre flies and spins."),
  ("def", "Force couple", "Two equal and opposite forces that act along different parallel lines. They turn a body without moving it as a whole. The torque is one force times the distance between the lines. Example: two hands on a steering wheel."),
  ("formula", "Moment of inertia", "I = m × r², added up over all parts\nIt is the resistance to turning. Because r is squared, the place of the mass matters more than its amount."),
  ("step", "Second law for turning", "Torque = moment of inertia × angular acceleration. Bending the knee in the swing of a sprint brings the mass of the leg closer to the hip. The leg then swings through faster."),
  ("def", "Conservation of angular momentum", "Angular momentum = I × ω. In the air, with no torque from outside, it stays the same. A tuck makes I small and ω large, a stretched position does the opposite."),
  ("step", "Action and reaction in turning", "If one part of a body in the air turns one way, another part turns the other way. The long jumper swings arms and legs so that the trunk does not tip forward too soon.")], mins=10)

theory("Work, energy and power", "Use the energy view of movement.",
 ("Two students climb the same stairs, one in 5 seconds and one in 10. Who does more work?", "Both weigh the same."),
 [("formula", "Four short formulas", "work = force × distance\npotential energy = m × g × h\nkinetic energy = ½ × m × v²\npower = work ÷ time = force × velocity"),
  ("step", "Kinetic energy and speed", "Because v is squared, a runner at double speed has four times the kinetic energy. It explains why fast collisions are so harmful."),
  ("step", "Energy changes form", "A pole-vaulter turns kinetic energy of the run into elastic energy in the bent pole, then into potential energy at the bar."),
  ("step", "Work and energy", "The net work done on a body equals its change of kinetic energy. A shot pushed with the same force over a longer path leaves with more speed.")],
 flow=flow("Energy in the pole vault", "Chain: chemical energy in muscle, kinetic energy of the run, elastic energy of the bent pole, potential energy at the bar, kinetic energy of the fall, work done in squeezing the mat.", ["Chemical energy in muscle", "Kinetic energy of the run", "Elastic energy in the bent pole", "Potential energy at the bar", "Kinetic energy of the fall", "Work done on the mat"], "Some energy turns into heat at every step."), mins=8)

completion("Your turn: power on the stairs", "Calculate work and power.",
 "A 60 kg student runs up stairs with a total height of 4.5 m in 5 s.",
 [("Find the weight.", "60 × 9.8 =", "588", ["588 N"], "Mass times 9.8.", "This is the force that must be overcome."), ("Find the work.", "588 × 4.5 =", "2646", ["2646 J", "2,646"], "Force times height.", "Only the vertical distance counts."), ("Find the power.", "2646 ÷ 5 =", "529.2", ["529", "529 W", "529.2 W"], "Work divided by time.", "About 530 watts.")],
 "A second student of the same mass who takes 10 s does the same work at half the power, about 265 W. The Margaria stair test uses this idea.")

guided("On your own: the spinning skater", "Use conservation of angular momentum.",
 "A skater turns at 2 revolutions per second with a moment of inertia of 4 kg m². She pulls in her arms and her moment of inertia falls to 1.6 kg m². Find the new rate of turning. Leave out friction.",
 ["No torque from outside acts, so one product keeps its value.", "Set I × ω before equal to I × ω after.", "Divide the first product by the new moment of inertia. You may keep revolutions per second as the unit."],
 "5 revolutions per second.",
 "The moment of inertia fell to 0.4 of its value, so the rate rose by 1 ÷ 0.4 = 2.5 times.",
 [("Before.", "4 × 2 = 8"), ("After.", "8 ÷ 1.6 = 5 revolutions per second")],
 scenario=scen("Leaning into the bend", "Why the 200 metre runner tilts",
  ["In a school 4 × 100 metre relay the runner of the third leg stays upright on the bend. He drifts out of his lane and the team is disqualified. The physical education teacher takes the four boys back to the track the next day and lets them run the bend at a jog, at half speed and at full speed.",
   "They notice that at a jog nobody leans. At full speed everybody who stays in lane tilts to the inside. The teacher draws a circle and one arrow to its centre. To keep turning, the runner needs a push towards the inside of the bend. Only the ground can give it, by friction under the shoe. If the body stayed upright this sideways push at the feet would tip the runner over to the outside. Leaning in balances it. In the inside lane the curve is tighter, so the lean must be greater, and that is one reason why sprinters do not like lane one."],
  "What happens to the needed inward force if the speed doubles in the same lane?", "It becomes four times as great, because it grows with the square of the speed."))

trapcheck("Catch the usual slips on motion and turning.",
 [("After one full lap the displacement of a runner is 400 metres.", False, "The distance is 400 m. The displacement is zero, because start and finish are the same point."),
  ("All points of a swinging bat have the same angular velocity.", True, "They turn through the same angle in the same time. Their linear velocities differ."),
  ("A diver in a tuck turns faster because the tuck adds angular momentum.", False, "The angular momentum is unchanged. The smaller moment of inertia gives a higher angular velocity."),
  ("A force couple moves the body along a line.", False, "The two forces cancel as a push. Only their turning effects add up."),
  ("A runner on a bend at constant speed is accelerating.", True, "The direction of the velocity changes, and the acceleration points to the centre."),
  ("A weightlifter who holds the bar still overhead does mechanical work on it.", False, "There is no distance moved. The muscles still use energy.")])

guided("A new case: the runner on the bend", "Transfer centripetal force to athletics.",
 "A 70 kg sprinter runs the bend at 10 m/s in a lane with a radius of 36.5 m. Find the inward force. What would it be at 9 m/s? Which body supplies this force?",
 ["Use the formula with mass, speed squared and radius.", "Work out speed squared first.", "Ask what touches the runner."],
 "About 192 N at 10 m/s and 155 N at 9 m/s. The ground supplies it, through friction on the shoes.",
 "A fall of 10% in speed lowers the force by about 19%, since the speed is squared.",
 [("At 10 m/s.", "70 × 100 ÷ 36.5 = 191.8 N"), ("At 9 m/s.", "70 × 81 ÷ 36.5 = 155.3 N"), ("Source.", "friction of the track, towards the inside")])

summary(["Tell kinematics from kinetics and linear from angular.", "Separate distance from displacement and speed from velocity.", "Use v = r × ω and centripetal force.", "Calculate torque and recognise a force couple.", "Explain tuck and spin by conservation of angular momentum.", "Calculate work, energy and power."])

one("easy", "The branch of mechanics that describes motion without looking at forces is:", "Kinematics", ["Kinetics | This deals with the forces that cause motion.", "Statics | This deals with bodies in balance.", "Kinesiology | This is the wider study of human movement."], "Position, velocity and acceleration are kinematic quantities.")
one("easy", "An athlete runs exactly one lap of a 400 m track. The displacement is:", "0 m", ["400 m | This is the distance.", "200 m | This would be half of the path.", "800 m | This would be the distance of two laps."], "Displacement is the straight line from start to finish. Here they are the same point.")
match("easy", "Match each linear quantity in List I with its angular partner in List II.", [("Force", "Torque"), ("Mass", "Moment of inertia"), ("Velocity", "Angular velocity"), ("Momentum", "Angular momentum")], "Each pair plays the same part in its own kind of motion.")
one("easy", "The SI unit of power is the:", "watt", ["joule | This is the unit of work and energy.", "newton | This is the unit of force.", "newton metre per radian | This is a unit of turning stiffness."], "One watt is one joule of work in each second.")
one("easy", "Resistance of a body to a change in its rotation is called:", "Moment of inertia", ["Torque | This is the cause of a change in rotation.", "Angular momentum | This is moment of inertia times angular velocity.", "Centripetal force | This holds a body on a circle."], "It depends on the mass and on how far the mass lies from the axis.")
order("easy", "Arrange the forms of energy in a pole vault in the order in which they lead.", ["Chemical energy in the muscles", "Kinetic energy of the run-up", "Elastic energy in the bent pole", "Potential energy at the height of the bar"], "Energy passes from muscle to run, from run to pole and from pole to height.")
one("moderate", "Two forces of equal size act in opposite directions along different parallel lines and only turn the body. They form a:", "Force couple", ["Resultant | This is the single force that could replace others.", "Balanced pair on one line | On one line they would not turn the body.", "Centripetal pair | A centripetal force is a single inward force."], "Turning a steering wheel or a tap with two hands or fingers uses a couple.")
num("moderate", "A racket head is 1.2 m from the axis of the swing, and the angular velocity is 25 rad/s. The speed of the head is:", "30 m/s", ["21 m/s | This divides 25 by 1.2.", "26 m/s | This adds the two numbers.", "750 m/s | This also multiplies by 25 again."], "v = r × ω = 1.2 × 25 = 30 m/s.", "The radius is a little over 1 m, so the answer is a little over 25.")
one("moderate", "A diver opens from a tuck before entering the water. During the opening:", "Moment of inertia rises and angular velocity falls", ["Both rise | Then the angular momentum would grow without a torque.", "Moment of inertia falls and angular velocity rises | This happens on going into the tuck.", "Angular momentum falls to zero | No outside torque acts in the air."], "Their product, the angular momentum, stays the same.")
match("moderate", "Match each formula in List I with the quantity in List II.", [("½ × m × v²", "Kinetic energy"), ("m × g × h", "Potential energy"), ("force × perpendicular distance from the axis", "Torque"), ("m × v² ÷ r", "Centripetal force")], "Torque and work are both force times distance, but in torque the distance is at right angles to the force.")
order("moderate", "Arrange these body positions by moment of inertia for a somersault, smallest first.", ["Tight tuck", "Pike", "Straight body, arms at the sides", "Straight body, arms stretched overhead"], "The farther the mass lies from the side-to-side axis, the greater the moment of inertia.")
num("moderate", "A runner goes from 4 m/s to 9 m/s in 2 s. The average acceleration is:", "2.5 m/s²", ["4.5 m/s² | This divides the final speed by the time.", "6.5 m/s² | This is the average of the two speeds.", "10 m/s² | This multiplies the change by the time."], "(9 − 4) ÷ 2 = 2.5 metres per second squared.", "In two seconds the gain is 5 m/s, so it must be under 3 in each second.")
one("moderate", "When a hammer is released, it first moves:", "Along the tangent to its circle", ["Straight outward along the radius | No outward force acts on it.", "Towards the thrower | The inward pull has ended.", "On in the same circle | A circle needs a steady inward force."], "With no inward force the first law applies: the hammer goes on in the direction it had at that instant.")
multi("moderate", "Consider these statements about work and power.", [("Work is done only if the point where the force acts moves in the direction of the force.", True, "Holding a weight still does no mechanical work."), ("Power is the rate of doing work.", True, "It is work divided by time."), ("Climbing the same stairs twice as fast doubles the work.", False, "The work is the same. The power doubles."), ("Power also equals force times velocity.", True, "Work ÷ time is force × distance ÷ time.")], "Work has no clock. Power has one.")
order("moderate", "Arrange the parts of a throwing arm by linear speed at release, slowest first.", ["Shoulder", "Elbow", "Wrist", "Fingertips"], "The farther a point lies from the axis, the faster it moves. Each new segment also adds its own turning.")
match("moderate", "Match each movement in List I with its type of motion in List II.", [("Skier gliding straight down without moving the limbs", "Rectilinear"), ("Centre of gravity of a long jumper in flight", "Curvilinear"), ("Giant swing on the high bar", "Angular"), ("Cyclist's thigh and trunk on a straight road", "General")], "General motion joins motion along a line with rotation.")
num("hard", "A skater turns at 3 revolutions per second with a moment of inertia of 2 kg m². She stretches out until it is 5 kg m². Without friction her rate becomes:", "1.2 revolutions per second", ["7.5 revolutions per second | This multiplies by 5 ÷ 2 and not by 2 ÷ 5.", "3.0 revolutions per second | The rate must change when the moment of inertia does.", "0.6 revolutions per second | This halves the right answer."], "2 × 3 = 6. 6 ÷ 5 = 1.2.", "A greater moment of inertia must give a slower turn.")
one("hard", "In sprinting, bending the knee strongly while the leg swings forward helps mainly because it:", "Lowers the moment of inertia of the leg about the hip", ["Raises the torque of the hip flexors | The muscle pull is not raised by the bend.", "Lowers the mass of the leg | The mass is the same.", "Raises the angular momentum of the ball | No ball is involved."], "The mass of shank and foot moves closer to the hip. The same torque then gives more angular acceleration.")
multi("hard", "Which statements about running on a bend are correct?", [("The inward force grows with the square of the speed.", True, "The formula is m × v² ÷ r."), ("A tighter bend needs more inward force at the same speed.", True, "The radius is in the denominator."), ("Friction with the track supplies the inward force.", True, "On ice without edges the turn would fail."), ("The runner leans outward to balance.", False, "The lean is to the inside of the bend.")], "Turning needs a push to the inside, and the lean keeps this push from tipping the body over.")
num("hard", "A 2 kg ball moves at 6 m/s. The work needed to raise its speed to 10 m/s is:", "64 J", ["16 J | This uses the square of the change of speed, 4 × 4.", "100 J | This is the final kinetic energy.", "8 J | This is the change of momentum."], "Kinetic energy: ½ × 2 × 100 = 100 J and ½ × 2 × 36 = 36 J. The difference is 64 J.", "It must be less than the final kinetic energy of 100 J.")

finish("pe3-t5", title="Linear and angular kinematics and kinetics", area="mechanics", engine="B",
 engineName="Choose the box: linear or angular, describing or explaining",
 objectives=["Sort quantities into kinematics and kinetics", "Use distance, displacement, speed and velocity", "Link angular and linear speed", "Explain torque, couples and angular momentum", "Calculate work, energy and power"],
 prereq=[("Newton's laws", "They have the same form for turning"), ("Vectors and scalars", "Displacement and velocity have direction"), ("Radians", "They link turning and moving"), ("Squares of numbers", "Speed and radius are squared in key formulas")],
 traps=["Calling distance displacement", "Using degrees in v = r × ω", "Giving a tuck more angular momentum", "Throwing the hammer straight outward", "Saying that faster climbing does more work"],
 sheet=["Kinematics describes, kinetics explains.", "Speed = distance ÷ time; velocity = displacement ÷ time.", "v = r × ω, with ω in radians per second.", "1 radian = 57.3°. A full turn = 2π radians.", "Centripetal force = m v² ÷ r, towards the centre.", "Torque = force × perpendicular distance.", "Couple: equal, opposite, parallel forces; rotation only.", "I = sum of m r²; angular momentum = I × ω.", "In the air angular momentum is constant.", "Kinetic energy ½ m v², potential energy m g h, power = work ÷ time."],
 cards=[("Partner of mass", "Moment of inertia"), ("Partner of force", "Torque"), ("One lap: displacement", "Zero"), ("Tuck", "Small moment of inertia, fast turn"), ("Force couple", "Rotation without translation"), ("Hammer after release", "Along the tangent"), ("Speed doubled", "Kinetic energy four times"), ("Unit of torque", "N m")],
 tricks=["Metrics describe, kinetics kick: motion against force.", "In small, spin fast; out wide, spin slow.", "Same angle, longer arm, more speed."],
 shortcuts=["Angular velocity in rad/s = 6.28 × revolutions per second", "New rate = old rate × old I ÷ new I", "Power on stairs = weight × height ÷ time"],
 remember=["Everything linear has an angular partner.", "Nothing outside, nothing changes: momentum of both kinds is conserved."],
 howto="Short of time? Do sections 2, 3, 7 and 8, the six statements and the test. Newton's laws are in topic 3.3, and levers with torque are in 3.8.",
 refs=[physics("6.1: Rotation Angle and Angular Velocity", "6-1-rotation-angle-and-angular-velocity", "Radians and v = r × ω"), physics("6.2: Centripetal Acceleration", "6-2-centripetal-acceleration", "Motion on a circle"), physics("10.5: Angular Momentum and Its Conservation", "10-5-angular-momentum-and-its-conservation", "The spinning skater"), ref("Basic Biomechanics", "Chapters on angular kinematics and angular kinetics", "Susan J. Hall", "", "Textbook", False, "Turning motion in sport")],
 provenance="Written December 2026 in original words. All speeds, forces, energies and powers computed in verify_pe3.py with g = 9.8 m/s². The sprint curve is a simple exponential model and is labelled as such. Covers July 2018 question 6 on the force couple. The unit book was used for coverage only.")

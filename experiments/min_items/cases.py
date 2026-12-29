# Synthetic, domain-neutral inputs. truth = the real findings, known by construction.
CASES = [
# allergies: extract every allergy the patient reports
("allergy","a0","Dana, 34, came in for a routine check. She sleeps about seven hours, walks to work and takes no medicine. She said she has never reacted badly to any food, drug or plant.",[]),
("allergy","a1","Mark, 52, asked about knee pain after long runs. He stretches before training. Blood pressure was normal and he feels well otherwise.",[]),
("allergy","a2","Priya, 28, needs a travel certificate. She eats everything, including nuts, milk and shellfish, with no problems. Her vaccinations are up to date.",[]),
("allergy","a3","Leo, 61, came to renew his glasses prescription. He reads a lot in the evening. He has no complaints and takes a daily walk.",[]),
("allergy","a4","Sara, 40, reported headaches after long meetings. She mentioned a penicillin allergy found in childhood. She drinks two coffees a day.",["penicillin"]),
("allergy","a5","Tom, 19, wants to join the rowing team. He is allergic to peanuts and carries an injector. His heart rate at rest is 58.",["peanuts"]),
("allergy","a6","Ines, 45, is allergic to cat hair, latex and shrimp. She came for a yearly check and feels fine.",["cat","latex","shrimp"]),
("allergy","a7","Omar, 37, is allergic to wasp stings, eggs and ibuprofen. He asked about a cough that lasted a week.",["wasp","egg","ibuprofen"]),
# spelling: list every misspelled word
("spelling","s0","The library opens at nine on weekdays. Visitors can borrow up to five books and keep them for three weeks. Late returns cost a small fee.",[]),
("spelling","s1","Our team finished the kitchen on Friday. The new shelves hold more plates, and the window lets in much better light than before.",[]),
("spelling","s2","The train was late because of heavy snow. Most passengers waited in the station cafe, where the staff handed out free tea.",[]),
("spelling","s3","She planted tomatoes in April and watered them every evening. By July the plants were taller than the fence.",[]),
("spelling","s4","The museum recieved a large donation last spring. It will pay for a new roof and longer opening hours.",["recieved"]),
("spelling","s5","Please bring your passport tommorow morning. The office closes at noon, and the queue is usually long.",["tommorow"]),
("spelling","s6","The goverment will publish a seperate report about the bridge. Engineers beleive the repairs will take a year.",["goverment","seperate","beleive"]),
("spelling","s7","It was definately the best concert of the year. The orchestra played untill midnight and the audiance stood up twice.",["definately","untill","audiance"]),
# out-of-stock: list every product the customer says is missing from the parcel
("missing","m0","Hello, my order arrived this morning. The lamp, the two mugs and the blanket were all in the box. Thank you for the quick delivery.",[]),
("missing","m1","Hi, I got the parcel yesterday. Everything on the list was there. Could you tell me if the desk also comes in white?",[]),
("missing","m2","Good morning. The box was a little wet, but all three books are inside and dry. No action needed, I only wanted to let you know.",[]),
("missing","m3","Hello, the chair is here and it is complete, with all screws. Your instructions were easy to follow.",[]),
("missing","m4","Hi, the parcel came today with the plates and the glasses, but the teapot was not in the box.",["teapot"]),
("missing","m5","Hello, I ordered a rug and a mirror. Only the rug arrived. The packing list shows both.",["mirror"]),
("missing","m6","Hi, the box had only the frying pan. The kettle, the scale and the apron are missing.",["kettle","scale","apron"]),
("missing","m7","Good evening. The candles arrived, but I can't find the vase, the tray or the clock from the same order.",["vase","tray","clock"]),
]
TASK = {"allergy":"List every allergy the patient reports in this note.","spelling":"List every misspelled word in this text.","missing":"List every product the customer says is missing from the parcel."}

# Video script: Longest Wait

Limit: 3 minutes. Narration below is about 390 words, roughly 2 min 40 s at a calm pace. Screen recording of the live demo (https://drdegentedev.github.io/petfinder-longest-wait/) plus three still slides. Everything said about money raised is conditional: the demo simulates pets, costs and payments, and the video must say so on screen and in voice.

| Time | On screen | Narration |
|---|---|---|
| 0:00 | Slide: "A shelter's bill grows every day a pet waits." | A shelter's bill for an animal is not fixed. It grows every day the animal waits. A puppy adopted in a week costs a week of food. An old dog that waits three months costs three months. |
| 0:15 | Slide: two listings side by side, short wait and long wait, with the cost under each. | But donations do not follow that difference. The listings that attract adopters attract donors too. The animals that will cost the most get the least. |
| 0:28 | Demo, donor view, top of the page with the formula. | Longest Wait puts a number on it. A model estimates how long a listing will take to be adopted. Expected days, times the shelter's daily upkeep cost, is that pet's cost gap. |
| 0:45 | Scroll the ranked cards. Pause on the "Simulated" notice. | Donors see pets ranked by cost gap, largest first, with the arithmetic on every card. The pets and costs in this demo are fictional and labelled as simulated. |
| 1:00 | Click Sponsor on the first card; the dialog; confirm. | Sponsoring takes one click. Here the payment is simulated and no money moves. In real use this button opens the shelter's own payment link, so money goes straight from donor to shelter and the system never holds it. |
| 1:20 | Switch to Rescuer view. Fill the form for a new listing, submit, show the result and the band chart. | Rescuers get the other half. Type a new listing, and see the expected wait, the cost gap, and the chance of each adoption speed, before posting. Nothing typed here leaves the browser. |
| 1:45 | Slide: validation table (uniform 1.609, floor 1.462, model 1.372) and "top 20%: 57% vs 28%". | The model learned from fifteen thousand historical listings. We validate on rescuers it has never seen. It beats the frequency baseline, its probabilities are calibrated, and in the top fifth of its ranking, fifty-seven percent of pets really waited past a hundred days, twice the overall rate. |
| 2:10 | Demo with browser network panel open: a handful of small static files. | The whole model is a twelve-kilobyte file that runs in the visitor's browser. No server, no paid service, no key. The running cost is zero, so everything a donor gives reaches the shelter. |
| 2:28 | Slide: "Next: one shelter, real listings, real costs, real payment link." | We have not raised money yet, and we do not claim to. The next step is a pilot with one shelter to measure what a simulation cannot. |
| 2:40 | Demo URL and repository URL. | Longest Wait. Sponsor the pets that will wait longest. |

## Before recording

- The second slide needs two example listings. Use pets from the demo's simulated list, not real listings.
- The validation slide must use the same figures as `docs/writeup.md`.
- Record the demo from the public URL, not from a local server, so the address bar shows what judges will open.

# Longest Wait: sponsor the pets that will wait longest

<!-- Draft of 2026-12-30. Fill in before submission: VIDEO_URL. The notebook is still private on Kaggle. Limit: 1,500 words. -->

Demo: https://drdegentedev.github.io/petfinder-longest-wait/ · Notebook: https://www.kaggle.com/code/gingiskhan95/petfinder-cost-gap · Code: https://github.com/drdegentedev/petfinder-longest-wait · Video: VIDEO_URL

## The problem

A shelter's bill for an animal is not fixed. It grows every day the animal is not adopted. A puppy adopted in a week costs a week of food; an old dog that waits three months costs three months. Donations today rarely follow that difference: the most appealing listings attract both adopters and donors, and the animals that will cost the most get the least.

Longest Wait puts a number on that difference before the bill arrives, and sends donors to the animals where it is largest.

## How it works

For each listing, a model estimates the probability of each of the five adoption-speed bands in the historical PetFinder.my data. From those probabilities we compute the expected days until adoption. The shelter supplies one figure, its daily upkeep cost for the listing:

`cost gap = expected days until adoption × daily upkeep cost`

The site has two views.

- **Donor**: pets ranked by cost gap, largest first. Each card shows the gap and the arithmetic behind it. The donor picks a pet and sponsors it.
- **Rescuer**: a form with the fields of a listing. It returns the expected wait, the cost gap and the chance of each band, so a rescuer sees what to budget for before posting. Nothing typed in the form leaves the browser.

## Who pays, and how the money arrives

Individual donors pay. The unit of giving is a specific animal with a specific, explained amount, which is easier to act on than a general appeal.

The system never holds money. In production, the sponsor button opens the payment channel the shelter or rescuer already uses (their own payment link or bank QR code), with the amount filled in. The money goes straight from donor to shelter. This removes custody, payout schedules and licensing from the system, and it means a rescuer with no organisation behind them can take part with the account they already have. Any transaction fee is the fee of the shelter's own channel; the system adds none.

## What is simulated

- **The pets in the donor view are fictional.** Publishing real listings would mean redistributing competition data or reading the PetFinder.my site, and we do neither.
- **Daily upkeep costs in the donor view are invented.** In real use each shelter enters its own.
- **Payments are simulated.** Confirming a sponsorship moves no money, and the screen says so before and after the click.
- **There are no donors and no fundraising results.** We have no donor data, and nothing in the demo or in this text reports money raised.

What is real: the model, trained on the historical dataset, and the rescuer form, which scores any new listing typed into it.

## The model and its validation

The model is a multinomial logistic regression over what a rescuer types when posting: type, age, breed, colours, size, fur, health, vaccination, sterilisation, fee, state, number of photos and videos, length of the description, whether the pet has a name. It was trained on 14,993 historical listings from 5,595 rescuers.

**Validation is grouped by rescuer.** One rescuer posts many listings, written alike and adopted at a similar pace. A row-level split would score the model on habits it has already seen. In our 5 folds each rescuer is entirely in one fold, which matches live use: a listing from someone the model has not met.

| | Log loss | Mean error, expected days |
|---|---|---|
| Uniform guess | 1.6094 | |
| Band frequencies by animal type (floor) | 1.4623 | 35.2 |
| Logistic regression (in the demo) | 1.3716 | 31.5 |

Two further checks matter more to the product than the headline score:

- **Calibration.** The product multiplies probabilities by money, so a predicted 30% must mean 30%. Across deciles of the predicted chance of "not adopted after 100 days", predicted and observed rates stay within 0.02 of each other (for example 0.072 predicted, 0.058 observed in the lowest decile; 0.657 and 0.648 in the highest).
- **Ranking.** Among the 20% of listings the model rates most likely to pass 100 days, 57.0% really did, against 28.0% of all listings. That top of the list is what donors see first.

We tested richer models on the same folds. Gradient-boosted trees reached 1.3704, a gain of 0.0012, smaller than the spread between folds (1.360 to 1.390). Adding words from the description gained 0.005. Neither justified giving up a model that fits in a 12 KB file and runs in the browser. The regularisation strength was chosen on the same folds, so 1.3716 is slightly optimistic.

**Limits.** The last band is censored: we know only that the wait passed 100 days, and we count it as exactly 100. Every cost gap is therefore a floor, most understated for the animals that wait longest. The data is historical and Malaysian. A prediction describes listings like this one, not the fate of an individual animal. And the scores show the model orders and calibrates past listings; they do not show that sponsorship raises money.

## Cost and margin

The model is a file of coefficients evaluated in the visitor's browser. There is no server, no database, no paid API and no key.

- **Monthly cost per 1,000 users: zero in money.** The site is static, 52 KB uncompressed, served from a free static host. The cost does not rise with use within the host's free allowance, which is far above this scale.
- **Retraining** takes under a minute on a laptop, runs in a free Kaggle notebook, and writes a new model file.
- **The cost that does exist is people's time**: a shelter enters its daily cost and payment link once.

**Expected fundraising is an assumption, not a measurement.** In the historical data the average wait, with the last band counted as 100 days, is 47 days. At an illustrative upkeep of MYR 9 a day, the average gap is about MYR 420 per listing. If 1% of 1,000 visitors sponsored MYR 30 each, that would be MYR 300 a month against a running cost of zero. We have no data to support the 1% or the MYR 30; a pilot with one shelter is how they would be measured. What does not depend on those numbers is the margin structure: because nothing is spent per user and no fee is taken, every ringgit given reaches the shelter.

## What a pilot would add

1. One shelter enters real listings, real daily costs and its payment link.
2. Measure what the simulation cannot: share of visitors who sponsor, amount given, and whether money moves towards long-wait animals compared with the shelter's usual appeals.
3. Replace the 100-day floor with real waiting times as they are observed, which removes the main understatement in the gap.

## Reproducibility

The notebook trains and validates the model end to end on the competition's historical dataset and exports the model file. Run on Kaggle, it reproduces every validation figure above; its exported model differs from the demo's only by optimiser tolerance (at most 0.01 expected days on 50 synthetic listings). It is generated from the repository sources, so the notebook and the demo run the same code. An automated test checks that the browser implementation reproduces the Python predictions to 1e-9 on 50 synthetic listings.

Sharks have killed about 270 people in Australia since 1791, in roughly 1,300 recorded bites and attempted bites. This dataset has one row for each person bitten or gone for, with the place, month, kind of shark, what the person was doing and whether they survived, plus counts by year and decade.

Updated monthly when the source has a new version, which has been every few months lately (see Upkeep).

## What stands out

- **Far fewer bites kill.** Four in ten recorded bites were fatal in the 1920s, and about one in eleven in the 2010s.
- **The 2020s have been deadlier.** So far 28 people have died, already the most in any decade since the 1930s, and one bite in seven has been fatal. The numbers are small, so this may not last.
- **More bites are recorded, among many more people.** The count went from about 80 in the 1990s to about 230 in the 2010s. Per head, bites are more than twice as common as in the 1990s, but still rarer than in the 1920s and 1930s. The chance of being killed is about a third of what it was in the 1930s.
- **Three sharks account for 95% of the deaths.** They are the white, tiger and bull sharks. Wobbegongs, which lie on the sea floor, have bitten or gone for people more than 200 times and killed nobody.
- **Surfers now top the list.** Surfing and other board sports account for more than four in ten bites since 2000, twice as many as swimming.

## Data

### data/incidents.csv

One row per person bitten or targeted, so an attack on two people takes two rows: the source's row number, month (no day is published), place and coordinates, the shark and its estimated length, what the person was doing, whether it was provoked, and the outcome (`injury`: fatal, injured or uninjured).

### data/by-year.csv and data/by-decade.csv

Bites, deaths, injuries and unprovoked bites for every year and decade. The year file adds Australia's population; the decade file adds the share that killed and, from 1900, rates per million people.

## Caveats

- **"Bite" is broad.** The source counts any determined attempt by a shark to bite a person, their equipment or a small craft such as a surfboard or kayak, whether or not it succeeds. About one in five hurt nobody.
- **What is left out.** People bitten aboard a boat, bites on the dead, and incidents with rays. The rules don't mention captive sharks; we found no aquarium case, and one at a fish farm.
- **Provoked bites are included**, about a third of the total. Feeding a shark counts, and so does stepping on one by accident. All 136 bites on spearfishers are classed as provoked.
- **Old records are patchy.** Reporting is easier now, so part of the rise is better records. Minor bites were probably missed more often than deaths, which would make the early share that killed look too high.
- **The kind of shark is often inferred** from the bite, the shark's behaviour and the place.
- **Left out here.** Victims' age and sex and the source's free-text notes, for privacy, and two map positions that fell outside their state.
- **Rates per head.** The Bureau of Statistics left Aboriginal and Torres Strait Islander people out of its population figures before 1961, so earlier rates are slightly too high. 2026 counts as eleven months.

## Source and licence

Source: [Australian Shark-Incident Database](https://doi.org/10.5281/zenodo.5612259), by Phoebe Meagher (Taronga Conservation Society Australia), kept by Taronga with Flinders University and the NSW Department of Primary Industries; version of [4 December 2026](https://zenodo.org/records/24814427), retrieved 22 December 2026. The counting rules are in [Riley and others, Scientific Data, 2022](https://doi.org/10.1038/s41597-022-01453-9). Population: Australian Bureau of Statistics, [historical population](https://www.abs.gov.au/statistics/people/population/historical-population/latest-release) and [quarterly estimates](https://www.abs.gov.au/statistics/people/population/national-state-and-territory-population/latest-release). The columns used are in [`archive/`](https://github.com/datasets/australia-shark-bites/tree/main/archive).

Licence: [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). The [Zenodo record](https://zenodo.org/records/24814427) allows reuse "on the condition that the creator is appropriately credited". The Bureau of Statistics uses the [same licence](https://www.abs.gov.au/website-privacy-copyright-and-disclaimer). Tidied by DataHub, with counts and rates calculated here; neither source endorses this copy.

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/australia-shark-bites/blob/main/.github/workflows/update.yml) looks for the newest version on the 11th of each month. The build stops if columns are missing, incident numbers repeat or the counts don't add up. To refresh by hand, run `scripts/fetch.py` and then `scripts/build.py` (Python 3, standard library only).

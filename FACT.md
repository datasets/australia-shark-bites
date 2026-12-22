# Fact sheet (excluded from DataHub sync)
Incidents 1,326; deaths 266 (January 1791 to November 2026, Zenodo v12, 4 December 2026). Uninjured 259 (19.5%); outcome unknown 2. Provoked 426 (32%), unprovoked 894, not classed 6.
Death share: 1920s 32/81 = 39.5%; 1930s 29/93 = 31.2%; 1990s 9/82 = 11.0%; 2000s 14/165 = 8.5%; 2010s 21/233 = 9.0% (1 in 11.1); 2020s 28/196 = 14.3% (1 in 7). Unprovoked only: 50.0%, 44.7%, 11.5%, 9.1%, 10.1%, 15.0%.
Decade deaths since the 1930s (29): 17, 17, 7, 9, 12, 9, 14, 21, then 28 so far in the 2020s.
Bites 1990s 82, 2010s 233 (2.84 times). Bites per million people a year: 1920s 1.36, 1930s 1.38, 1990s 0.45, 2010s 0.98, 2020s 1.06 (2.4 times the 1990s). Deaths per million a year: 1930s 0.430, 2020s 0.151 (35%). 2026 is weighted as 11/12 of a year.
Deaths by shark: white 100, tiger 86, bull 67 = 253 of 266 (95.1%); wobbegong 223 incidents, 0 deaths. Since 2000: surfing and boards 253 of 594 (42.6%), swimming 127. January 240 incidents, the most of any month; December 166.
Counting rules: Riley et al. 2022, Methods (doi 10.1038/s41597-022-01453-9). Wobbegongs living on the sea floor: general knowledge.
Coordinates blanked: 348 Forbes Island (longitude 4034), 1220 Seacliff Beach SA (longitude 152.98, off New South Wales).

```
python3 -c "
import csv,collections
C=collections.Counter
r=list(csv.DictReader(open('data/incidents.csv'))); f=[x for x in r if x['injury']=='fatal']
print(len(r),len(f),C(x['injury'] for x in r),C(x['provoked'] for x in r))
for d in csv.DictReader(open('data/by-decade.csv')): print(d['years'],d['bites'],d['deaths'],d['death_share'],d['unprovoked_death_share'],d['bites_per_million_a_year'],d['deaths_per_million_a_year'])
print(C(x['shark'] for x in f)); print('wobbegong',sum(x['shark']=='Wobbegong' for x in r))
print('since 2000',C(x['activity'] for x in r if x['year']>='2000')); print(sorted(C(x['month'][5:] for x in r).items()))
"
```

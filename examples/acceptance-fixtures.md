# Acceptance fixtures (target spec)

These examples are **proposed language constructs** for the target Controlled English system described in `SPEC.md`.
They are not all supported by the current MAE parser. They serve as acceptance-test fixtures for future implementation.

## 1. Parallel constructions across domains

### Nested entities and containment

Culinary:
A ceramic bowl containing two cups of cooked rice combined with half a cup of lentils and topped with three tablespoons of toasted sesame seeds.

TTRPG:
An abandoned fortress containing a hidden chamber guarded by three mercenaries carrying swords made of silver.

### Conditional actions

Culinary:
If the sauce is too thick, add one tablespoon of warm water at a time until the sauce reaches the desired consistency.

TTRPG:
If the gate is locked, strike the gate using a heavy hammer until the gate breaks or the guards arrive.

### Temporal sequencing

Culinary:
After washing and draining the rice, transfer the rice to a saucepan containing two cups of beef broth before adding the remaining ingredients.

TTRPG:
After searching and securing the chamber, escort the prisoners to a village surrounded by stone walls before returning to the fortress.

### Exceptions and exclusions

Culinary:
Combine all the ingredients except the butter in a large bowl, and refrigerate the mixture for at least thirty minutes.

TTRPG:
Escort all the prisoners except the captured assassin to a fortified village, and guard the prisoners for at least three hours.

### Alternatives and fallback conditions

Culinary:
Use either two tablespoons of melted butter or three tablespoons of olive oil unless the mixture already contains sufficient fat.

TTRPG:
Use either a silver sword or a magical dagger unless the creature is immune to magical weapons.

### Purpose and causation

Culinary:
Reduce the temperature of the oven in order to prevent the bread from burning because the surface of the bread is already dark brown.

TTRPG:
Close the entrance to the chamber in order to prevent the prisoners from escaping because the guards are unconscious.

### Distribution and grouping

Culinary:
Divide the dough into four equal portions, and fill each portion with two tablespoons of a mixture consisting of minced beef and chopped onions.

TTRPG:
Divide the soldiers into four equal groups, and equip each group with two shields made of iron and three weapons made of silver.

### Simultaneous actions

Culinary:
While the rice is simmering in a covered saucepan, prepare a sauce consisting of crushed tomatoes, minced garlic and two tablespoons of olive oil.

TTRPG:
While the guards are searching the abandoned fortress, prepare an escape route consisting of three underground passages connected by hidden doors.

### Relative clauses

Culinary:
Discard any tomatoes that contain visible mould or that have an unpleasant smell.

TTRPG:
Avoid any creatures that carry poisoned weapons or that possess the ability to become invisible.

### Comparative conditions

Culinary:
If the temperature of the oil is greater than 180 degrees Celsius, reduce the heat until the temperature is between 160 and 170 degrees Celsius.

TTRPG:
If the distance between the heroes and the creature is greater than thirty metres, approach the creature until the distance is between ten and fifteen metres.

## 2. Advanced culinary examples

C01:
500 grams of boneless chicken thighs cut into pieces measuring approximately three centimetres in length and coated with a mixture consisting of two tablespoons of olive oil, one teaspoon of smoked paprika and half a teaspoon of sea salt.

C02:
If the sauce begins to boil before the chicken is cooked, reduce the heat to low and continue cooking until the chicken reaches an internal temperature of at least 74 degrees Celsius.

C03:
Replace each tablespoon of butter with one tablespoon of olive oil if the recipe must exclude dairy products, but do not replace the butter used for preparing the pastry.

C04:
Repeat the process of adding one tablespoon of water and stirring the mixture for thirty seconds until the dough becomes smooth or the total quantity of added water reaches half a cup.

C05:
Transfer the cooked lentils to a bowl containing two cups of cooked rice, combine the contents of the bowl with one cup of beef broth, and divide the resulting mixture into four equal portions.

C06:
If the mixture contains more than two cups of liquid, simmer the mixture without a lid for ten minutes; otherwise, cover the saucepan and continue cooking for fifteen minutes.

C07:
A roasted chicken stuffed with a mixture consisting of cooked rice combined with chopped mushrooms, dried cranberries and walnuts toasted using a dry frying pan.

C08:
For every cup of uncooked rice, use two cups of water and half a teaspoon of salt, unless the rice has been soaked for longer than thirty minutes.

## 3. Advanced TTRPG examples

T01:
The heroes respond to a disturbing warning delivered by a frightened merchant who lives in a village surrounded by an ancient forest, which leads the heroes to an abandoned fortress containing a hidden chamber, but the heroes must also deal with professional hunters searching for a missing person.

T02:
A group of between three and five experienced mercenaries accompanied by two trained wolves and equipped with weapons made of silver patrols the forest surrounding a ruined temple.

T03:
If at least one hero enters the chamber without carrying a source of light, summon two hostile creatures from the nearest unoccupied passage; otherwise, allow the heroes to investigate the chamber without interruption.

T04:
The heroes must recover three ancient artifacts hidden within separate temples before the next full moon in order to prevent the resurrection of a creature imprisoned beneath the capital city.

T05:
Whenever a creature carrying a magical weapon attacks a target located within five metres of the creature, increase the damage inflicted on the target by two points unless the target is immune to magical damage.

T06:
Roll one six-sided die. If the result is between one and three, generate a group of two hostile hunters. If the result is four or five, generate a wounded merchant carrying a sealed letter. If the result is six, generate an abandoned wagon containing three wooden chests.

T07:
The merchant agrees to reveal the location of the hidden temple if the heroes return the stolen necklace or offer an item worth at least fifty gold coins, unless the heroes have previously threatened the merchant.

T08:
A narrow passage located beneath an abandoned castle leads to a circular chamber containing a stone altar surrounded by six pillars carved with symbols depicting creatures that inhabit the surrounding forest.

## 4. Implicit-to-explicit rewriting test cases

| Implicit construction            | Explicit alternative                         |
| -------------------------------- | -------------------------------------------- |
| Chicken with rice                | Chicken accompanied by rice                  |
| A merchant with two guards       | A merchant accompanied by two guards         |
| A bowl with rice                 | A bowl containing rice                       |
| A chest with gold coins          | A chest containing gold coins                |
| Cut the bread with a knife       | Cut the bread using a knife                  |
| Strike the shield with a hammer  | Strike the shield using a hammer             |
| A table of oak                   | A table made of oak                          |
| A sword of silver                | A sword made of silver                       |
| A castle in a forest             | A castle located within a forest             |
| A saucepan on a stove            | A saucepan located on a stove                |
| Cook for twenty minutes          | Cook for a duration of twenty minutes        |
| Guard the gate for three hours   | Guard the gate for a duration of three hours |
| A sauce of tomatoes and garlic   | A sauce consisting of tomatoes and garlic    |
| A group of hunters and merchants | A group consisting of hunters and merchants  |
| A letter from a merchant         | A letter originating from a merchant         |
| Broth from roasted chicken       | Broth obtained from roasted chicken          |

## 5. Deliberately ambiguous examples that must fail

A01: Add rice and lentils with butter.
A02: The heroes attack a merchant with a sword.
A03: Add chopped carrots and onions.
A04: Two cups of rice and lentils.
A05: Three guards and merchants carrying swords.
A06: Place the bowl beside the saucepan and cover it.
A07: Cook the rice and stir the sauce for twenty minutes.
A08: The heroes must recover the sword or the shield and the necklace.

## 6. Maximum-complexity acceptance tests

### Culinary

After rinsing and draining two cups of uncooked brown rice, combine the rice with one cup of red lentils and three cups of beef broth in a saucepan containing one tablespoon of melted butter.

If the mixture begins to boil before the lentils become tender, reduce the heat to low and cover the saucepan using a lid made of glass; otherwise, continue cooking without a lid for a duration of five minutes.

Whenever the quantity of liquid remaining in the saucepan becomes less than half a cup, add one quarter of a cup of warm water and stir the mixture using a wooden spoon.

Repeat the process until both the rice and the lentils are tender, but do not add more than two cups of additional water.

After removing the saucepan from the heat, divide the resulting mixture into four equal portions and serve each portion accompanied by either grilled chicken or roasted vegetables.

### TTRPG

After investigating a disturbing warning delivered by a frightened merchant carrying a sealed letter, the heroes travel to an abandoned fortress located within a forest inhabited by hostile creatures.

If the entrance to the fortress is guarded by more than three mercenaries, the heroes must either locate an alternative entrance or persuade at least one guard to reveal the location of a hidden passage; otherwise, the heroes may enter the fortress through the main gate.

Whenever a hero enters a chamber containing a magical artifact, roll one six-sided die and generate a hostile creature if the result is greater than four.

Repeat the process until the heroes have recovered three artifacts made of silver, but do not generate more than six hostile creatures within the fortress.

After recovering all three artifacts, the heroes must return the artifacts to the merchant in order to receive a reward consisting of two hundred gold coins and a map depicting the location of a forgotten temple.

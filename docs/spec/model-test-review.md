## Exercise 8.1: Unit Testing of Models

Are all valid attribute combinations covered?
Are boundary values (e.g., empty content, maximum field length, invalid state) tested?
Are invalid inputs and edge cases explicitly handled in the tests?

## Aproach

We looked over the test files test_beziehung_rezept_zutat.py, test_rezept.py and test_zutatenzeile.py and mapped the tests to the equivalence class partitions, boundary value analysis and decision table from lab 7 (test-design.md). We looked whether at all and if so how the implemented tests are covered. 

In the file rezept_service.py we implemented the restriction of a 60 character limit for the ingredient (zutatenname), as we previously had forgotten that.

The missing tests regarding boundary value analysis for ingredients and recipes were also added (lower bound, upper bound and out of bounds).


primary entity:
Are all valid attribute combinations covered?
--> yes as there is only one valid combination
Are boundary values (e.g., empty content, maximum field length, invalid state) tested?
--> none other than empty field for rezept name
Are invalid inputs and edge cases explicitly handled in the tests?
--> none other than missing portion amount

child entity:
Are all valid attribute combinations covered?
--> nope, a lot are missing, as there a lot of possible comnbinations, only one combination was tested
Are boundary values (e.g., empty content, maximum field length, invalid state) tested?
--> none other than empty
Are invalid inputs and edge cases explicitly handled in the tests?
--> those that are implemented all raise a ValueError

entitiy-relation:
Are all valid attribute combinations covered?
--> yes
Are boundary values (e.g., empty content, maximum field length, invalid state) tested?
--> not applicable
Are invalid inputs and edge cases explicitly handled in the tests?
--> no, error cases such as missing ingredients or mapping an already existing ingredient list from another recipe to a second are not implemented/tested


added tests:
test_rezept from line 44 
test_zutatenzeile from line 30
test_kalenderdienst_stubs has the tests regarding the calendar/seasons feature and a test regarding the stubs

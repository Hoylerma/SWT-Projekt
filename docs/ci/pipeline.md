1. triggers
   push und pull requests da wi ram meisten, bzw. eig nur damit arbeiten und somit der main branch immer gesichert ist (also dass keine fehler übernommen/ übersehen werden) für manuelle runs haben wir workflow_dispatch hinzugef"ugt, weil schaden tuts nicht udn somit kann man mederzeit manuell noch nen run starten

3. runner
   ubuntu-latest weil die uafgabe das verlangt und 
4. environment
   python Version 3.12, weil unser project damit konfiguriert ist, andere sprachen und/oder versionen gibts nich
6. jobs and steps
   backend, bzw die bisher implemntierten tests und frontend von dem was da ist. Unser frontend ist ja zum aktuellen zeitpuntk nicht vollständig implementiert, deswegen wird auch nur der build geprüft da noch keine frontend tests implementeirt sind.
   live external dependency and production DB sind nciht drin, weil wir keine DB implemnteiert haben, tests laufen mit in-memory db, live external dependency wird aktuell auch nur gemocked
8. parity with local
   phase a commands sind alle in CI steps drin (siehe backend steps)
   CI fails locally, passes on GitHub: manuell durch gehen, local noch bei jemand anderem testen, wenn beide failen ci file anschauen ob commands noch passen
   CI passes locally, fails on GitHub: genau gleiches vorgehen 

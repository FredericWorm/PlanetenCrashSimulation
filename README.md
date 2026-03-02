Funktionsweise

Voll-elastische Kollisionen berechnet wie hier: https://www.imada.sdu.dk/u/rolf/Edu/DM815/E10/2dcollisions.pdf

Verwendung von echten SI-Werten in der Simulation

Verwendung der Verlet-Integration zwischen Schritten: https://en.wikipedia.org/wiki/Verlet_integration


Erstellen der Simulation

1.

Erstellen der Simulation ohne Meteorit, vorspielen bis zur ggb. Zeit des Einschlags

2.

Meteorit Erstellen, wo der Zielplanet (Erde) ist und Geschwindigkeit, die der Meteorit beim Einschlag haben soll, addieren

3.

Rückwärts spielen der Simulation bis t = 0 mit Verlet-Integration

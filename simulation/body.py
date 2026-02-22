import numpy as np

class Body:
    '''
    Eine Klasse, die einen 2-dimensionalen runden Koerper, wie z.B. einen Planeten darstellt.

    Attribute
    ---------
    _name : str
        Der Name des Koerpers.
    _mass : float
        Die Masse des Koerpers.
    _position : np.ndarray
        Die 2-dimensionale Position des Koerpers.
    _velocity : np.ndarray
        Die 2-dimensionale vektorielle Geschwindigkeit des Koerpers.
    _radius : float
        Der Radius des Koerpers.
    '''

    def __init__(self, name: str, mass: float, position: np.ndarray, velocity: np.ndarray, radius: float):
        self._name = name
        self._mass = mass
        self._position = position
        self._velocity = velocity
        self._radius = radius

    @property
    def name(self) -> str:
        return self._name

    @property
    def mass(self) -> float:
        return self._mass

    @property
    def radius(self) -> float:
        return self._radius

    @property
    def position(self) -> np.ndarray:
        return self._position

    @position.setter
    def position(self, value: np.ndarray):
        self._position = value

    @property
    def velocity(self) -> np.ndarray:
        '''
        Gibt die Geschwindigkeit dieses Koerpers.

        Gibt
        ----
        np.ndarray
        Die Geschwindigkeit.
        '''
        return self._velocity

    @velocity.setter
    def velocity(self, value: np.ndarray):
        '''
        Setzt die Geschwindigkeit dieses Koerpers.

        Parameter
        ---------
        value : np.ndarray
            Der neue Wert der Geschwindigkeit.
        '''
        self._velocity = value

    @property
    def kinetic_energy(self) -> float:
        '''
        Gibt die kinetische Energie dieses Koerpers.

        Gibt
        ----
        float
        Kinetische Energie.
        '''
        return 0.5 * self._mass * np.linalg.norm(self._velocity) ** 2

    def gravitational_force(self, other_body: Body, gravity_constant: float) -> float:
        '''
        Gibt den Betrag der Gravitationskraft wie beschrieben im Newtonschen Gravitationsgesetz.
        https://de.wikipedia.org/wiki/Newtonsches_Gravitationsgesetz#Massenpunkte

        Parameter
        ---------
        other_body : Body
            Der zweite Koerper.
        gravity_constant : float
            G, die Gravitationskonstante.

        Gibt
        ----
        float
        Gravitationskraft.
        '''
        return gravity_constant * self._mass * other_body._mass / self.distance_to(other_body) ** 2

    def gravitational_potential_energy(self, other_body: Body, gravity_constant: float) -> float:
        '''
        Gibt den Betrag der potentiellen Gravitationsenergie wie beschrieben im Newtonschen Gravitationsgesetz.
        https://de.wikipedia.org/wiki/Newtonsches_Gravitationsgesetz#Massenpunkte

        Parameter
        ---------
        other_body : Body
            Der zweite Koerper.
        gravity_constant : float
            G, die Gravitationskonstante.

        Gibt
        ----
        float
        Potentielle Gravitationsenergie.
        '''
        return -gravity_constant * self._mass * other_body._mass / self.distance_to(other_body)

    def direction_to(self, other_body: Body) -> np.ndarray:
        '''
        Gibt den einheitlichen Richtungsvektor von diesem Koerper in Richtung des gegeben Koerpers.

        Parameter
        ---------
        other_body : Body
            Der zweite Koerper.

        Gibt
        ----
        np.ndarray
        Richtungsvektor.
        '''
        delta = other_body._position - self._position
        norm = np.linalg.norm(delta)
        if norm < 1e-10:
            return np.array([0.0, 0.0])
        return delta / norm

    def distance_to(self, other_body: Body) -> float:
        '''
        Gibt den Betrag der Distanz von diesem Koerper zum gegeben Koerpers.

        Parameter
        ---------
        other_body : Body
            Der zweite Koerper.

        Gibt
        ----
        float
        Distanz.
        '''
        return max(np.linalg.norm(self._position - other_body._position), 1e-10)

    def collides_with(self, other_body: Body) -> bool:
        '''
        Gibt einen Wahrheitswert, ob dieser Koerper mit dem gegebenen Koerper kollidiert.

        Parameter
        ---------
        other_body : Body
            Der zweite Koerper.

        Gibt
        ----
        bool
        Wahr, wenn die Koerper kollidieren.
        '''
        return self.distance_to(other_body) < self._radius + other_body._radius

    def copy(self) -> Body:
        '''
        Gibt eine tiefe Kopie dieses Koerpers.

        Gibt
        ----
        Body
        Kopie dieses Koerpers.
        '''
        return Body(self._name, self._mass, self._position.copy(), self._velocity.copy(), self._radius)
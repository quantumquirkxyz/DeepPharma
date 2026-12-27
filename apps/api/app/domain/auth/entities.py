from dataclasses import dataclass


@dataclass(frozen=True)
class Scope:
    """A named authorization capability."""

    name: str

    def __post_init__(self) -> None:
        if not self.name:
            raise ValueError("scope name cannot be empty")


@dataclass(frozen=True)
class Role:
    """A role and the capabilities granted to it."""

    name: str
    scopes: tuple[Scope, ...]

    @classmethod
    def from_name(cls, name: str) -> "Role":
        return cls(name=name, scopes=ROLE_SCOPES.get(name, ()))


@dataclass(frozen=True)
class User:
    """The auth-relevant user data used by application policies."""

    id: int
    username: str
    role: Role
    center_ids: frozenset[int]


ROLE_SCOPES: dict[str, tuple[Scope, ...]] = {
    "administrador_sistema": (
        Scope("inventory:read"),
        Scope("inventory:write"),
        Scope("alerts:manage"),
    ),
    "farmaceutico": (
        Scope("inventory:read"),
        Scope("inventory:write"),
        Scope("alerts:manage"),
    ),
    "administrador_farmacia": (
        Scope("inventory:read"),
        Scope("inventory:write"),
    ),
    "ingeniero_ml": (Scope("inventory:read"),),
}

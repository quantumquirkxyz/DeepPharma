"""Load synthetic development data; refuses to run outside DEV_MODE."""

from app.database import SessionLocal
from app.demo_seed import dev_mode_enabled, seed_demo_data


def main() -> None:
    if not dev_mode_enabled():
        raise SystemExit(
            "Demo seed disabled. Set DEV_MODE=true explicitly for local development."
        )
    with SessionLocal() as db:
        result = seed_demo_data(db)
    print("Synthetic demo seed loaded.")
    print(f"Login: {result['username']} / {result['password']}")
    print(
        "Fixtures: "
        f"{result['inventory_rows']} inventory, "
        f"{result['prediction_rows']} predictions, "
        f"{result['alert_rows']} alerts."
    )


if __name__ == "__main__":
    main()

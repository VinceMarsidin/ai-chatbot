"""Meet hoe goed het model werkt met Hit-rate@3 en vergelijkt met een basislijn."""
import pandas as pd
from sklearn.model_selection import train_test_split

from recommend import KeuzevakModel, laad_breed


def hit_rate_at_3(echte_keuzes, voorspellingen):
    """Aandeel studenten waarbij de echte keuze in de top 3 stond."""
    hits = sum(echt in [vak for vak, _ in top] for echt, top in zip(echte_keuzes, voorspellingen))
    return hits / len(echte_keuzes)


def basislijn(train, test):
    """Adviseer iedereen de 3 populairste vakken uit de trainingsdata."""
    top3 = train["gekozen_vak"].value_counts().head(3).index
    return test["gekozen_vak"].isin(top3).mean()


if __name__ == "__main__":
    breed = laad_breed()
    train, test = train_test_split(
        breed, test_size=0.2, random_state=42, stratify=breed["gekozen_vak"]
    )
    print(f"Train: {len(train)} studenten, test: {len(test)} studenten\n")

    model = KeuzevakModel(k=5).fit(train)
    score = hit_rate_at_3(test["gekozen_vak"].tolist(), model.top3(test))
    print(f"Hit-rate@3 KNN (k=5):        {score:.1%}")
    print(f"Hit-rate@3 basislijn:        {basislijn(train, test):.1%}")
    print(f"Richtlijn uit de opdracht:   60.0%")

    print("\nProefjes met andere waarden van k (alleen ter vergelijking):")
    for k in [3, 5, 10, 15, 25]:
        m = KeuzevakModel(k=k).fit(train)
        print(f"  k={k:<3} Hit-rate@3 = {hit_rate_at_3(test['gekozen_vak'].tolist(), m.top3(test)):.1%}")
"""Tests for step 1.3. They read the given sample and contracts made here: no network."""

import pytest

from main import TRAPS, SampleContract, load, report, trap_counts, traps_in

SAMPLE = load()
CLEAN = (
    "Double room: GBP 120.00 per room per night, 1 May 2027 to 30 September 2027. "
    "Release: 14 days before arrival. Cancellation: free until 21 days before arrival, then 50% of the stay."
)


def contract(text: str, cid: str = "acme-sc-90") -> SampleContract:
    return SampleContract(id=cid, supplier="Acme Test Hotel, Lindos", text=text)


# traps_in


def test_a_clean_contract_has_no_traps():
    assert traps_in(CLEAN) == set()


@pytest.mark.parametrize(
    ("change", "trap"),
    [
        (("GBP 120.00", "120.00"), "no_currency"),
        (("per room", "per person"), "per_person"),
        (("per room", "Per Person"), "per_person"),
        (("1 May 2027", "1/5/27"), "numeric_dates"),
        (("1 May 2027", "01/05/2027"), "numeric_dates"),
        (("Release: 14 days before arrival. ", ""), "no_release"),
        (
            ("Cancellation: free until 21 days before arrival, then 50% of the stay.", "Non-refundable after booking."),
            "no_cancellation",
        ),
        (("Cancellation: free until", "Cancellations are free until"), "cancellation_in_prose"),
    ],
)
def test_each_trap_is_found(change, trap):
    assert traps_in(CLEAN.replace(*change)) == {trap}


@pytest.mark.parametrize("currency", ["GBP 120.00", "EUR 120.00", "£120.00", "€120.00"])
def test_each_way_of_writing_a_currency_counts(currency):
    assert "no_currency" not in traps_in(CLEAN.replace("GBP 120.00", currency))


def test_words_that_contain_a_currency_code_do_not_count():
    assert "no_currency" in traps_in(CLEAN.replace("GBP 120.00", "120.00 (see GBPX schedule)"))


def test_a_release_period_in_any_case_counts():
    assert "no_release" not in traps_in(CLEAN.replace("Release:", "RELEASE PERIOD"))


def test_missing_cancellation_terms_are_not_also_prose():
    assert traps_in(CLEAN.replace("Cancellation: free until 21 days before arrival, then 50% of the stay.", "")) == {
        "no_cancellation"
    }


def test_terms_somewhere_else_count_as_prose_not_as_missing():
    text = CLEAN.replace("Cancellation: free until 21 days before arrival, then 50% of the stay.", "")
    assert traps_in(text + "Cancellations: see attached schedule.") == {"cancellation_in_prose"}


def test_a_contract_can_have_many_traps():
    text = "Studio: 64.00 per person per night, 1/5/27 to 31/10/27."
    assert traps_in(text) == {"no_currency", "per_person", "numeric_dates", "no_release", "no_cancellation"}


# trap_counts


def test_the_samples_trap_counts():
    assert trap_counts(SAMPLE) == {
        "no_currency": 8,
        "per_person": 7,
        "numeric_dates": 10,
        "no_release": 11,
        "no_cancellation": 3,
        "cancellation_in_prose": 10,
    }


def test_every_trap_is_counted_even_at_zero():
    assert trap_counts([contract(CLEAN)]) == dict.fromkeys(TRAPS, 0)
    assert list(trap_counts([])) == list(TRAPS)


# report


def test_the_samples_report():
    assert report(SAMPLE) == [
        "no release period: 11 of 40 (28%)",
        "dates written in numbers, such as 1/6/27: 10 of 40 (25%)",
        "cancellation terms in a sentence, with no 'Cancellation:' label: 10 of 40 (25%)",
        "no currency stated: 8 of 40 (20%)",
        "a rate per person, not per unit: 7 of 40 (18%)",
        "no cancellation terms: 3 of 40 (8%)",
        "no trap at all: 15 of 40 (38%)",
    ]


def test_ties_keep_the_order_of_traps():
    contracts = [contract(CLEAN.replace("per room", "per person")), contract(CLEAN.replace("GBP ", ""), "acme-sc-91")]
    assert report(contracts) == [
        "no currency stated: 1 of 2 (50%)",
        "a rate per person, not per unit: 1 of 2 (50%)",
        "no trap at all: 0 of 2 (0%)",
    ]


def test_a_clean_sample_reports_only_the_clean_line():
    assert report([contract(CLEAN)]) == ["no trap at all: 1 of 1 (100%)"]


def test_an_empty_sample_reports_nothing_found():
    assert report([]) == ["no trap at all: 0 of 0 (0%)"]


def test_percentages_round_halves_up():
    # 1 of 8 is 12.5%: written as 13%.
    contracts = [contract(CLEAN.replace("per room", "per person"))] + [
        contract(CLEAN, f"acme-sc-{n}") for n in range(91, 98)
    ]
    assert report(contracts)[0] == "a rate per person, not per unit: 1 of 8 (13%)"

"""The shared payout model for the server and offline casino audit."""
import math

RTP_PERCENT = 93
BETA_RTP_PERCENT = 94

RISKWHEEL_PAYOUTS = (
    (5, 15), (25, 13), (50, 12), (75, 16), (100, 15),
    (150, 14), (200, 8), (250, 4), (300, 3),
)
ROULETTE_PAYOUTS = (
    (10, 900), (20, 1_100), (30, 1_000), (40, 1_000), (50, 920),
    (100, 3_470), (200, 1_280), (500, 300), (1_000, 30),
)
BETA_RISKWHEEL_PAYOUTS = (
    (5, 15), (25, 13), (50, 12), (75, 12), (100, 19),
    (150, 14), (200, 8), (250, 4), (300, 3),
)
BETA_ROULETTE_PAYOUTS = (
    (10, 900), (20, 1_100), (30, 1_000), (40, 1_000), (50, 920),
    (100, 3_370), (200, 1_380), (500, 300), (1_000, 30),
)
ROULETTE_JACKPOT = ROULETTE_PAYOUTS[-1][0]
DICE_EXACT_PAYOUT_PERCENT = 6 * RTP_PERCENT
DICE_EVEN_PAYOUT_PERCENT = 2 * RTP_PERCENT
DICE_CHOICES = frozenset(("odd", "even", "low", "high", "1", "2", "3", "4", "5", "6"))
ROCKET_MIN_MULTIPLIER = 1.0
ROCKET_MAX_MULTIPLIER = 5.0
VAULT_PAYOUTS = (55, 80, 100, 137)
BETA_VAULT_PAYOUTS = (55, 80, 100, 141)
ROCKET_TICKETS = 1_000_000_000
VAULT_KEYS = ("left", "right")


def pay_percent(amount, percent, rng):
    """Round to whole Kovbucks with the exact fractional expected value."""
    whole, fraction = divmod(amount * percent, 100)
    return whole + int(fraction != 0 and rng.randrange(100) < fraction)


def weighted_payout(table, rng, total):
    ticket = rng.randrange(1, total + 1)
    for index, (value, weight) in enumerate(table):
        ticket -= weight
        if ticket <= 0:
            return value, index
    raise ValueError("Invalid casino payout weights")


def roll_dice(choice, rng, *, rtp=RTP_PERCENT):
    roll = rng.randrange(1, 7)
    if choice.isdigit():
        percent = 6 * rtp if roll == int(choice) else 0
    else:
        won = {"odd": roll % 2 == 1, "even": roll % 2 == 0, "low": roll <= 3, "high": roll >= 4}
        percent = 2 * rtp if won[choice] else 0
    return {"roll": roll, "choice": choice, "payout_percent": percent}


def rocket_crash_point(rng):
    roll = rng.random()
    rtp = RTP_PERCENT / 100
    if roll >= rtp:
        return ROCKET_MIN_MULTIPLIER
    if roll <= rtp / ROCKET_MAX_MULTIPLIER:
        return ROCKET_MAX_MULTIPLIER
    return rtp / roll


def rocket_outcome(draw):
    # A payable displayed hundredth stays available until the next tick.
    # Reaching the cap alive is distinct from crashing on that tick.
    return {
        "crash_at": math.ceil(draw * 100) / 100,
        "auto_cashout_at_cap": draw == ROCKET_MAX_MULTIPLIER,
        "round_payout": True,
    }


def beta_rocket_outcome(rng):
    # At hundredth h, exactly floor(94 * tickets / h) draws survive.
    # Integer thresholds round the return down, including at the cap.
    ticket = rng.randrange(1, ROCKET_TICKETS + 1)
    last_payable = (BETA_RTP_PERCENT * ROCKET_TICKETS) // ticket
    cap = int(ROCKET_MAX_MULTIPLIER * 100)
    capped = last_payable >= cap
    return {
        "crash_at": min(cap, max(100, last_payable + 1)) / 100,
        "auto_cashout_at_cap": capped,
        "round_payout": True,
    }


def open_vault(choice, amount, rng, *, payouts=VAULT_PAYOUTS):
    offers = list(payouts)
    rng.shuffle(offers)
    return {
        "choice": choice,
        "offer": pay_percent(amount, offers[int(choice) - 1], rng),
        "winning_key": rng.choice(VAULT_KEYS),
    }

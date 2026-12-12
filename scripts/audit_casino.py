"""Offline RTP audit using server rules. Run with python -m scripts.audit_casino."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
import math
from random import Random

from app import casino_math as rules, casino_slots as slots

STAKE = 137
SEED = 93_0112


@dataclass
class Stats:
    payout: int = 0
    squared: int = 0
    wins: int = 0
    refunds: int = 0
    empty: int = 0
    jackpots: int = 0
    loss_run: int = 0
    longest_loss: int = 0

    def record(self, payout, stake, jackpot=False):
        self.payout += payout
        self.squared += payout * payout
        self.wins += payout > stake
        self.refunds += payout == stake
        self.empty += payout == 0
        self.jackpots += jackpot
        self.loss_run = self.loss_run + 1 if payout < stake else 0
        self.longest_loss = max(self.longest_loss, self.loss_run)

    def summary(self, rounds, stake, target_rtp):
        rtp = self.payout / rounds / stake
        spread = math.sqrt(max(0, self.squared / rounds / stake**2 - rtp**2))
        margin = 1.96 * spread / math.sqrt(rounds)
        assert abs(rtp - target_rtp / 100) <= 4 * margin, (rtp, margin)
        return (f"{100*rtp:6.3f}% ±{100*margin:.3f} п.п. | "
                f"выигрыш {100*self.wins/rounds:6.2f}% | нулевая выплата {100*self.empty/rounds:6.2f}% | "
                f"возврат ставки {100*self.refunds/rounds:5.2f}% | "
                f"джекпоты {self.jackpots:,} | длиннейшая серия минусов {self.longest_loss}")


def audit(label, rounds, seed, preview):
    rng = Random(seed)
    rtp = rules.BETA_RTP_PERCENT if preview else rules.RTP_PERCENT
    roulette = rules.BETA_ROULETTE_PAYOUTS if preview else rules.ROULETTE_PAYOUTS
    riskwheel = rules.BETA_RISKWHEEL_PAYOUTS if preview else rules.RISKWHEEL_PAYOUTS
    offers = rules.BETA_VAULT_PAYOUTS if preview else rules.VAULT_PAYOUTS
    stats = Stats()
    stake = 100 if label == "Рулетка" else STAKE
    if label.startswith("Ракетка"):
        target = int(label.split()[-1])

    for _ in range(rounds):
        jackpot = False
        if label == "Слоты":
            outcome = slots.spin(rng, preview=preview)
            payout = rules.pay_percent(stake, outcome["payout_percent"], rng)
            jackpot = outcome["jackpot"]
        elif label == "Рулетка":
            payout, _ = rules.weighted_payout(roulette, rng, 10_000)
            jackpot = payout == rules.ROULETTE_JACKPOT
        elif label == "Риск-колесо":
            percent, _ = rules.weighted_payout(riskwheel, rng, 100)
            payout = rules.pay_percent(stake, percent, rng)
        elif label.startswith("Кубик"):
            outcome = rules.roll_dice(label.split()[-1], rng, rtp=rtp)
            payout = rules.pay_percent(stake, outcome["payout_percent"], rng)
        elif label.startswith("Сейф"):
            outcome = rules.open_vault(label.split()[1], stake, rng, payouts=offers)
            payout = outcome["offer"]
            if label.endswith("ключ"):
                payout = payout * 2 if outcome["winning_key"] == "left" else 0
        else:
            outcome = (rules.beta_rocket_outcome(rng) if preview else
                       rules.rocket_outcome(rules.rocket_crash_point(rng)))
            alive = target < round(outcome["crash_at"] * 100) or outcome["auto_cashout_at_cap"]
            payout = rules.pay_percent(stake, target, rng) if alive else 0
        stats.record(payout, stake, jackpot)
    return label, stats.summary(rounds, stake, rtp)


class FixedRoll:
    def __init__(self, value):
        self.value = value

    def randrange(self, *args):
        return self.value


def exact_check(preview):
    if preview:
        rtp = rules.BETA_RTP_PERCENT
        for table, tickets in ((rules.BETA_ROULETTE_PAYOUTS, 10_000), (rules.BETA_RISKWHEEL_PAYOUTS, 100)):
            total = sum(rules.weighted_payout(table, FixedRoll(ticket), tickets)[0]
                        for ticket in range(1, tickets + 1))
            assert total == rtp * tickets
        for choice in rules.DICE_CHOICES:
            total = sum(rules.roll_dice(choice, FixedRoll(face), rtp=rtp)["payout_percent"]
                        for face in range(1, 7))
            assert total == 6 * rtp
        assert sum(rules.BETA_VAULT_PAYOUTS) == 4 * rtp
        assert len(rules.VAULT_KEYS) == 2  # 2× with one good key preserves every offer's value.
        for h in range(100, 501):
            survivors = rtp * rules.ROCKET_TICKETS // h
            assert h * survivors <= rtp * rules.ROCKET_TICKETS
            for ticket, expected in ((survivors, True), (survivors + 1, False)):
                outcome = rules.beta_rocket_outcome(FixedRoll(ticket))
                alive = h < round(outcome["crash_at"] * 100) or outcome["auto_cashout_at_cap"]
                assert alive == expected, (h, ticket)
        # Each possible fractional remainder over all integer bet sizes.
        for fraction in range(100):
            assert sum(rules.pay_percent(100 + fraction, 101, FixedRoll(ticket))
                       for ticket in range(100)) == (100 + fraction) * 101
        base, _, jackpots, _ = slots.measure_strips()
        assert base == slots.BASE_TOTAL
        assert base + slots.BETA_DOUBLE_TICKETS + 2 * slots.BETA_TRIPLE_TICKETS == rtp * slots.TOTAL_STOPS
        print(f"Exact beta {rtp}% | {slots.TOTAL_STOPS:,} slot grids, {jackpots} jackpots, "
              "10 dice bets, 4 vaults and both keys, 401 rocket exits and all rounding residues", flush=True)
        return

    assert sum(w for _, w in rules.ROULETTE_PAYOUTS) == 10_000
    assert sum(p*w for p, w in rules.ROULETTE_PAYOUTS) == rules.RTP_PERCENT * 10_000
    assert sum(w for _, w in rules.RISKWHEEL_PAYOUTS) == 100
    assert sum(p*w for p, w in rules.RISKWHEEL_PAYOUTS) == rules.RTP_PERCENT * 100
    assert sum(rules.VAULT_PAYOUTS) == rules.RTP_PERCENT * 4
    assert rules.DICE_EXACT_PAYOUT_PERCENT == rules.RTP_PERCENT * 6
    assert rules.DICE_EVEN_PAYOUT_PERCENT == rules.RTP_PERCENT * 2
    base, matched, jackpots, maximum = slots.measure_strips()
    assert base == slots.BASE_TOTAL
    assert base + slots.DOUBLE_TICKETS + 2*slots.TRIPLE_TICKETS == rules.RTP_PERCENT*slots.TOTAL_STOPS
    print(f"Exact model {rules.RTP_PERCENT}% | slots {slots.TOTAL_STOPS:,} grids, {matched:,} matches, "
          f"{jackpots} jackpot grids, max ×{3*maximum/100:.2f}", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rounds", type=int, default=3_000_000)
    parser.add_argument("--beta", action="store_true")
    args = parser.parse_args()
    if args.rounds <= 0:
        parser.error("--rounds must be positive")
    exact_check(args.beta)
    labels = ["Слоты", "Рулетка", "Риск-колесо"]
    labels += ["Кубик " + choice for choice in sorted(rules.DICE_CHOICES)]
    labels += [f"Сейф {box} {action}" for box in range(1, 5) for action in ("забрать", "ключ")]
    labels += [f"Ракетка {target}" for target in (100, 101, 149, 200, 300, 499, 500)]
    print(f"{args.rounds:,} rounds per strategy, {args.rounds * len(labels):,} total", flush=True)
    with ProcessPoolExecutor(max_workers=6) as pool:
        futures = [pool.submit(audit, label, args.rounds, SEED+i, args.beta) for i, label in enumerate(labels)]
        for f in futures:
            label, result = f.result()
            print(f"{label:<22} {result}", flush=True)


if __name__ == "__main__":
    main()

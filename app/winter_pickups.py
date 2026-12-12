"""Private, server-simulated collectibles for each participant in a room."""
import math
import random

from app import beta, models
from app.db import SessionLocal, begin_game_write
from app.polar_express import can_walk
from app.snow_arena import LIMIT, box_hit, clear_line
from app.thin_ice import coords, tile_at
from app.winter_arcade import SNOW_LIMIT, add_snow, award, counter, today


def spawn_point(game, key, player, rng):
    if key == "thin_ice":
        options = [coords(i) for i in range(len(game.floes))
                   if game.supports(i, future=2) and game.floes[i].wear < .75]
        options = [(x,z) for x,z in options if 1.4 < math.hypot(x-player.x,z-player.z) < 4.5
                   and game.safe((x+player.x)/2,(z+player.z)/2, future=1)]
        return rng.choice(options) if options else None
    if key == "polar_express":
        options = [(rng.uniform(-.45,.45), player.z + rng.choice((-1,1))*rng.uniform(1.7,3.8))
                   for _ in range(24)]
        return next(((x,z) for x,z in options if can_walk(x,z,False) and
                     (z < -1.32 or .16 < z < 7.18 or z > 8.7)), None)
    for _ in range(24):
        angle = rng.uniform(0, math.tau)
        distance = rng.uniform(2, 4)
        x, z = player.x + math.cos(angle)*distance, player.z + math.sin(angle)*distance
        if abs(x) < LIMIT-.5 and abs(z) < LIMIT-.5 and not box_hit(x,z,.55) and clear_line(player.x,player.z,x,z):
            return x,z
    return None


class MatchRewards:
    def __init__(self, key):
        self.key = key
        self.players = {}
        self.recorded_wins = set()
        self.rng = random.Random()

    def visible(self, uid):
        entry = self.players.get(uid)
        return entry["drops"] if entry else []

    def advance(self, game, members):
        if game.phase not in ("playing", "finished"):
            return
        day = today()
        for uid, member in members.items():
            actor = game.actors.get(member.id)
            if actor is None or actor.bot or (beta.deployed() and not member.full_game):
                continue
            entry = self.players.get(uid)
            if not entry or day != entry["day"]:
                with SessionLocal() as db:
                    daily = db.get(models.ArcadeWinterDaily, (uid, self.key, day))
                    snowflakes = daily.snowflakes if daily else 0
                entry = dict(day=day, snowflakes=snowflakes, drops=[], next=game.time+2)
                self.players[uid] = entry
            if game.phase == "finished":
                self.finish(game, uid, member, actor, entry)
                continue
            if not member.connected:
                continue
            if entry["snowflakes"] >= SNOW_LIMIT or not self.eligible(game, actor):
                continue
            drops = entry["drops"]
            drops[:] = [d for d in drops if d["until"] > game.time and
                        (self.key != "thin_ice" or game.supports(tile_at(d["x"], d["z"])))]
            for drop in drops:
                if math.hypot(actor.x-drop["x"], actor.z-drop["z"]) >= .7:
                    continue
                with SessionLocal() as db:
                    begin_game_write(db)
                    daily = counter(db, uid, self.key, day)
                    amount = add_snow(db, daily, 1, full_game=member.full_game)
                    total = daily.snowflakes
                    db.commit()
                entry["snowflakes"] = total
                drops.remove(drop)
                if amount:
                    game.emit("snowflake", actor=actor.id, x=drop["x"], z=drop["z"], total=total)
                if total >= SNOW_LIMIT:
                    drops.clear()
                break
            if game.time >= entry["next"] and len(drops) < 2:
                point = spawn_point(game, self.key, actor, self.rng)
                if point:
                    drops.append(dict(id=round(game.time*20), x=point[0], z=point[1], until=game.time+20))
                    entry["next"] = game.time+12.4
                else:
                    entry["next"] = game.time+.8

    def eligible(self, game, actor):
        if self.key == "thin_ice":
            return actor.alive and actor.grounded and game.safe(actor.x, actor.z)
        if self.key == "snow_arena":
            return actor.hp > 0
        return actor.x <= 1.48

    def finish(self, game, uid, member, actor, entry):
        if uid in self.recorded_wins or not member.connected:
            return
        if self.key == "polar_express":
            won = game.winner is True
        elif self.key == "snow_arena":
            won = game.winner == actor.team
        else:
            won = game.winner == actor.id
        if won:
            with SessionLocal() as db:
                begin_game_write(db)
                amount = award(db, uid, self.key, entry["day"], full_game=member.full_game)
                db.commit()
            if amount:
                game.emit("daily_reward", actor=actor.id, amount=amount)
        self.recorded_wins.add(uid)

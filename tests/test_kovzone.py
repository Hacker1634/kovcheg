import math

from fastapi import FastAPI, Request
from fastapi.testclient import TestClient
import pytest

from app import models
from app.api import kovzone
from app.auth import current_user
from app.kovzone import DT, FLIGHT, Drop, Match, Player, WEAPONS
from app.kovzone_world import BUILDINGS, LIMIT, blocked, obstruction, terrain


def make_match(mode="solo",bots=False,seed=83):
    count=4 if mode=="duo" else 12 if bots else 2
    return Match(mode,[Player(f"p{i}",f"Player {i}", i%2 if mode=="duo" else i, bots) for i in range(count)],seed)


def ground_player(game,id="p0",x=0,z=0):
    player=game.players[id]
    player.x,player.z=x,z
    player.y=terrain(x,z)
    player.stage="ground"
    return player


def control(game,player,actions=(),**kwargs):
    game.input(player.id,{"actions":list(actions),"x":0,"z":0,"yaw":0,"pitch":0,
                          "aim":False,"fire":False,"run":False,**kwargs})


def advance(game,seconds):
    for _ in range(round(seconds/DT)):
        game.advance()


def test_scale_and_accessible_buildings():
    assert (LIMIT/12.7)**2>20
    assert len(BUILDINGS)>=40
    house=BUILDINGS[11]
    doorway=house.x+house.door*.24
    z=house.z-house.d/2
    assert not blocked(doorway,z,house.y)
    assert blocked(house.x-house.w*.41,z,house.y)
    assert obstruction((house.x-house.w*.41, house.y+.72,z-3),(0,0,6))<.6
    center=(house.x-house.w/2+doorway-1.3)/2
    assert obstruction((center,house.y+1.55,z-3),(0,0,4))>.95
    assert obstruction((doorway,house.y+1.2,z-3),(0,0,4))>.95


def test_jump_parachute_land_and_auto_eject():
    game=make_match()
    first=game.players["p0"]
    control(game,first,("jump",))
    game.advance()
    assert first.stage=="fall"
    control(game,first,("chute",),z=1)
    game.advance()
    assert first.stage=="fall"
    advance(game,.72)
    assert first.stage=="chute"
    advance(game,FLIGHT+16)
    assert all(player.stage=="ground" for player in game.players.values())
    assert math.isclose(first.y,terrain(first.x,first.z),abs_tol=1.6)


def test_supplies_guns_reloading_and_healing():
    game=make_match()
    p=ground_player(game,x=-11,z=18)
    for kind in ("spark","vector","horizon","ammo","armor","med"):
        game.add_drop(kind,p.x,p.z)
        game.take(p,game.drops[game.drop_id])
    assert len(p.weapons)==2 and p.gun.code=="horizon"
    assert p.armor==50 and p.med==1
    assert p.ammo==58
    assert any(drop.kind=="vector" for drop in game.drops.values())
    p.gun.clip=1
    control(game,p,("reload",))
    advance(game,WEAPONS["horizon"]["reload"]+.1)
    assert p.gun.clip==7 and p.ammo==52
    p.hp=41
    control(game,p,("heal",))
    advance(game,2.8)
    assert p.hp==84 and p.med==0


def test_loot_has_height_and_wall_constraints():
    game=make_match()
    home=BUILDINGS[7]
    x=home.x-home.w*.4
    z=home.z-home.d/2
    runner=ground_player(game,x=x,z=z-.75)
    game.drops.clear()
    game.add_drop("med",x,z+.75)
    assert game.nearest(runner) is None
    game.drops.clear()
    game.add_drop("med",x,z-.57,height=runner.y+3.2)
    assert game.nearest(runner) is None


def test_car_drives_and_duo_passenger_can_exit():
    game=make_match("duo")
    car=next(iter(game.vehicles.values()))
    rider=ground_player(game,x=car.x+1,z=car.z)
    mate=ground_player(game,"p2",x=car.x-.9,z=car.z)
    game.drops.clear()
    game.interact(rider)
    game.interact(mate)
    assert car.seats==[rider.id,mate.id]
    old=car.x,car.z
    for _ in range(18):
        control(game,rider,z=1)
        game.advance()
    assert math.hypot(car.x-old[0],car.z-old[1])>2
    assert math.hypot(mate.x-car.x,mate.z-car.z)<1
    game.interact(mate)
    assert mate.vehicle==-1 and car.seats==[rider.id]


def test_duo_knock_revive_and_victory_without_friendly_fire():
    game=make_match("duo")
    p=ground_player(game,"p0",-84,78)
    mate=ground_player(game,"p2",-84.6,78)
    enemy=ground_player(game,"p1",-87,78)
    assert p.hp==200
    game.hurt(p,110,enemy)
    assert p.hp==90 and not p.knock
    game.hurt(p,110,enemy)
    assert p.hp==0 and p.knock>0
    game.interact(mate)
    advance(game,3.4)
    assert p.hp==36 and not p.knock
    game.eliminate(enemy,p)
    game.eliminate(game.players["p3"],p)
    game.advance()
    assert game.phase=="finished" and game.winner==p.team
    assert p.place==1


def test_simulated_solo_bots_settle_and_zone_stays_nested():
    game=make_match(bots=True,seed=6)
    for _,_,x,z,r,xx,zz,rr,_ in game.circles:
        assert math.hypot(xx-x,zz-z)+rr<r
    for _ in range(5400):
        game.advance()
        if game.phase=="finished":
            break
    assert game.phase=="finished" and game.winner is not None
    assert max(p.kills for p in game.players.values())>=1


def test_messages_reject_nonfinite_data_and_invalid_buttons():
    for delta in ({"x":float("nan")},{"seq":True},{"actions":["invent"]},{"fire":1},{"actions":"jump"}):
        with pytest.raises(ValueError):
            kovzone.parse_input({"type":"input","seq":2,**delta})


def test_two_clients_room_and_shared_flight_state(monkeypatch):
    hub=kovzone.ZoneHub()
    monkeypatch.setattr(kovzone,"hub",hub)
    app=FastAPI()
    app.include_router(kovzone.router)
    app.include_router(kovzone.socket_router)

    def user(request:Request):
        n=int(request.headers.get("X-Simulated-User","1"))
        return models.User(id=n,telegram_id=123400+n,first_name=f"Player {n}")

    app.dependency_overrides[current_user]=user
    app.dependency_overrides[kovzone.get_db]=lambda:None
    monkeypatch.setattr(kovzone,"character_wardrobe",lambda db,uid:{"cape":"wardrobe_cape_k"} if uid==1 else {})
    base="/api/arcade/kovzone"
    p1={"X-Simulated-User":"1"}
    p2={"X-Simulated-User":"2"}
    with TestClient(app) as client:
        first=client.post(base+"/rooms",headers=p1,json={"mode":"duo","bots":True}).json()
        second=client.post(base+"/join",headers=p2,json={"code":first["code"]}).json()
        assert first["code"]==second["code"] and first["me"]!=second["me"]
        assert client.post(base+"/start",headers=p2).status_code==403
        tokens=[client.post(base+"/ticket",headers=h).json()["ticket"] for h in (p1,p2)]
        with client.websocket_connect("/ws/kovzone") as a,client.websocket_connect("/ws/kovzone") as b:
            a.send_json({"ticket":tokens[0]})
            b.send_json({"ticket":tokens[1]})
            a.receive_json()
            b.receive_json()
            summary=client.post(base+"/start",headers=p1).json()
            assert summary["battle"]["phase"]=="flight"
            assert len(summary["battle"]["players"])==4
            player=next(p for p in summary["battle"]["players"] if p["id"]==first["me"])
            assert player["wardrobe"]=={"cape":"wardrobe_cape_k"}
            assert client.post(base+"/flight",headers=p1,json={"action":"other"}).status_code==422
            assert client.post(base+"/flight",headers=p1,json={"action":"jump"}).json()["accepted"]
            while True:
                message=b.receive_json()
                battle=message.get("battle")
                if battle and any(p["id"]==first["me"] and p["stage"]=="fall" for p in battle["players"]):
                    break
            assert battle["time"]<FLIGHT
            assert not client.post(base+"/flight",headers=p1,json={"action":"jump"}).json()["accepted"]
            assert client.post(base+"/flight",headers=p1,json={"action":"chute"}).json()["accepted"]
            while True:
                battle=b.receive_json().get("battle")
                if battle and any(p["id"]==first["me"] and p["stage"]=="chute" for p in battle["players"]):
                    break
            assert sum(e["kind"]=="dive" and e["actor"]==first["me"] for e in battle["events"])==1
            assert len({p["team"] for p in battle["players"]})==2
        client.post(base+"/leave",headers=p1)
        client.post(base+"/leave",headers=p2)


def test_island_layout_and_approaches():
    from app.kovzone_world import PROPS, CRATES, POI, CARS
    assert len(POI) >= 10 and LIMIT >= 136
    for house in BUILDINGS:
        for side in (-1, 1):
            for i in range(7):
                x = house.x + house.door*.24
                z = house.z + side*(house.d/2+i*.4)
                assert not blocked(x,z,max(house.y,terrain(x,z))), (x,z)
    for x,z in CARS:
        assert not blocked(x,z,terrain(x,z),2)
    fixtures = PROPS[len(CRATES):]
    for i, prop in enumerate(fixtures):
        for other in BUILDINGS + fixtures[:i]:
            assert (abs(prop.x-other.x) >= (prop.w+other.w)/2+.2 or
                    abs(prop.z-other.z) >= (prop.d+other.d)/2+.2)


def test_flight_routes_have_varied_headings_and_land_endpoints():
    directions = set()
    for seed in range(24):
        game = make_match(seed=seed)
        x,z,a,b = game.route
        assert terrain(x,z)>0 and terrain(a,b)>0
        assert math.hypot(a-x,b-z)>210
        directions.add((a>x,b>z))
        game.time = FLIGHT
        assert game.plane_position()[:2] == pytest.approx((a,b))
    assert len(directions)==4


def test_sprint_jump_keeps_direction_and_heal_above_half():
    game=make_match()
    p=ground_player(game,x=-24,z=22)
    for i in range(10):
        control(game,p,actions=["hop"] if i==3 else [],x=1,run=True)
        game.advance()
        if i==3:
            assert p.vy>0 and p.vx>7
    assert p.x>-21 and p.y>terrain(p.x,p.z)+.1
    p.med,p.hp=1,181
    control(game,p,["heal"])
    advance(game,3)
    assert p.hp==200 and p.med==0


def test_bot_loses_sight_behind_wall():
    g=make_match()
    b=BUILDINGS[0]
    x=b.x+b.w*.45
    a=ground_player(g,"p0",x,b.z+b.d/2+1)
    o=ground_player(g,"p1",x,b.z+b.d/2-1)
    a.yaw=0
    assert not g.can_see(a,o)
    a.current_target=o.id
    a.ai_at=g.time+2
    g.ai(a)
    assert a.current_target is None and not a.fire
    a.x=o.x=b.x+b.door*.24
    assert g.can_see(a,o)
    o.team=a.team
    assert not g.can_see(a,o)


def test_buggy_no_spin_at_rest_reverse_and_braking():
    game=make_match()
    car=game.vehicles[0]
    p=ground_player(game,x=car.x+.65,z=car.z)
    game.drops.clear()
    game.interact(p)
    yaw=car.angle
    p.mx=1
    game.tick_buggy(p)
    assert car.angle==yaw
    p.mx=0
    p.mz=-1
    for _ in range(8): game.tick_buggy(p)
    assert car.speed<0 and p.yaw==car.angle
    p.mz=1
    for _ in range(10): game.tick_buggy(p)
    assert car.speed>0

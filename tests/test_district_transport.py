"""選址的交通便利：交流道只算能上下的，區公所要落在自己的行政區內。"""
from etl.build_district_transport import junctions, offices

SQUARE = [[(120.1, 22.9), (120.3, 22.9), (120.3, 23.1), (120.1, 23.1), (120.1, 22.9)]]


def node(name, lon=120.2, lat=23.0):
    return {"lon": lon, "lat": lat, "tags": {"highway": "motorway_junction", **({"name": name} if name else {})}}


def test_only_interchanges_you_can_exit_count():
    kept = junctions([node("永康交流道"), node("台南系統交流道"), node("東山服務區"), node("關廟休息站"),
                      node("開礦村一號平交路口"), node(None)])
    assert [j["name"] for j in kept] == ["永康交流道", None]


def test_district_office_must_sit_inside_its_district():
    shapes = {"永康區": {"rings": SQUARE}, "新市區": {"rings": SQUARE}, "中西區": {"rings": SQUARE}}
    found = offices([
        {"tags": {"name": "永康區公所"}, "lon": 120.2, "lat": 23.0},
        {"tags": {"name": "臺南市新市區公所"}, "center": {"lon": 120.21, "lat": 23.01}},
        {"tags": {"name": "中西區區公所"}, "lon": 121.5, "lat": 25.0},  # 不在區內：不用
    ], shapes)
    assert set(found) == {"永康區", "新市區"}


def test_hubs_take_the_harbour_not_the_railway_station_named_after_it():
    from etl.build_district_transport import hubs

    found = hubs([
        {"lon": 120.160, "lat": 22.990, "tags": {"name": "安平港", "railway": "station", "operator": "國營臺灣鐵路股份有限公司"}},
        {"center": {"lon": 120.145, "lat": 22.985}, "tags": {"name": "安平港", "landuse": "harbour"}},
        {"center": {"lon": 120.2058, "lat": 22.9504}, "tags": {"name": "臺南機場", "aeroway": "aerodrome", "iata": "TNN"}},
        {"lon": 120.2857, "lat": 22.9248, "tags": {"name": "台南", "railway": "station", "operator": "台灣高速鐵路股份有限公司"}},
    ])
    assert found["port"]["point"] == [120.145, 22.985]
    assert found["airport"]["name"] == "臺南機場" and found["hsr"]["osm_name"] == "台南"

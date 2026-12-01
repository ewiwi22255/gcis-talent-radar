import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock
import requests
from engine import street_geocoder as g


def feature(district='永康區', name='中山南路', coordinates=None):
    return {'properties': {'countrycode':'TW','city':'臺南市','district':district,
            'name':name,'osm_key':'highway','osm_id':123},
            'geometry':{'type':'Point','coordinates':coordinates or [120.235,23.015]}}


class StreetGeocoderTests(unittest.TestCase):
    def test_wrong_district_or_road_is_not_used(self):
        self.assertIsNone(g.select_road([feature(district='安南區')], '永康區', '中山南路'))
        self.assertIsNone(g.select_road([feature(name='中山北路')], '永康區', '中山南路'))

    def test_village_in_district_field_is_checked_against_the_district_boundary(self):
        # Photon returns 永康區中山南路 with district=六合里 (a village); the point itself is inside 永康區.
        inside = feature(district='六合里', coordinates=[120.2283361, 23.0126954])
        self.assertEqual(g.select_road([inside], '永康區', '中山南路')['coordinates'], [120.2283361, 23.0126954])
        # The same road name with a village label but a point in 安南區 is still rejected.
        elsewhere = feature(district='某里', coordinates=[120.1735, 23.0557])
        self.assertIsNone(g.select_road([elsewhere], '永康區', '中山南路'))

    def test_valid_road_and_invalid_coordinates(self):
        self.assertEqual(g.select_road([feature()], '永康區', '中山南路')['precision'], 'road_segment')
        self.assertIsNone(g.select_road([feature(coordinates=[0,0])], '永康區', '中山南路'))

    def test_cache_prevents_repeated_provider_calls(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(g,'CACHE_DIR',Path(tmp)), patch.object(g.requests,'get') as get:
            get.return_value = Mock(**{'json.return_value': {'features':[feature()]}})
            first=g.locate_road('永康區','中山南路')
            self.assertEqual(first, g.locate_road('永康區','中山南路'))
            get.assert_called_once()

    def test_timeout_does_not_fabricate_location(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(g,'CACHE_DIR',Path(tmp)), patch.object(g.requests,'get',side_effect=requests.Timeout):
            with self.assertRaises(g.StreetLookupError):
                g.locate_road('永康區','中山南路')

    def test_unknown_road_does_not_call_provider(self):
        with patch.object(g.requests,'get') as get:
            with self.assertRaises(ValueError):
                g.locate_road('永康區','不存在的路')
            get.assert_not_called()

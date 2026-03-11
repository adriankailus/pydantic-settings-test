import os
import unittest
from unittest import mock

from src import configuration


class TestConfig(unittest.TestCase):
    def test_conf_initialization(self):
        interval = 73
        conf = configuration.Config(interval=interval)

        self.assertEqual(conf.interval, interval)

    def test_apply_yaml_config(self):
        interval = 62
        conf = configuration.Config()
        file_content = f"""{{
            interval: "{interval}"
        }}""".encode("utf-8")

        conf.reload_with_yaml_config(file_content)

        self.assertEqual(interval, conf.interval)

    @mock.patch.dict(os.environ, {"PREF_INTERVAL": "62"})
    def test_conf_env_variables_take_precedence_over_init(self):
        interval = 73
        config_file = f"interval: {interval}".encode("utf8")
        conf = configuration.Config(interval=interval)
        self.assertEqual(62, conf.interval)
        # still takes precedence after in-place reload
        conf.reload_with_yaml_config(config_file)
        self.assertEqual(62, conf.interval)

    @mock.patch.dict(os.environ, {"dataStorePath": "/test-data"})
    def test_conf_env_variables_take_precedence_over_init_camel_case(self):
        path = "/data"
        config_file = f"data_store_path: {path}".encode("utf8")
        conf = configuration.Config(data_store_path=path)
        self.assertEqual("/test-data", conf.data_store_path)
        # still takes precedence after in-place reload
        conf.reload_with_yaml_config(config_file)
        self.assertEqual("/test-data", conf.data_store_path)

    @mock.patch.dict(os.environ, {"data_store_path": "/test-data"})
    def test_conf_env_variables_take_precedence_over_init_name(self):
        path = "/data"
        config_file = f"data_store_path: {path}".encode("utf8")
        conf = configuration.Config(data_store_path=path)
        self.assertEqual("/test-data", conf.data_store_path)
        # still takes precedence after in-place reload
        conf.reload_with_yaml_config(config_file)
        self.assertEqual("/test-data", conf.data_store_path)

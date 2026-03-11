from typing import Annotated

import yaml
from pydantic import (
    AliasChoices,
    AliasGenerator,
    BeforeValidator,
    Field
)
from pydantic.alias_generators import to_camel
from pydantic_settings import BaseSettings, PydanticBaseSettingsSource, SettingsConfigDict

# Support the pref_ prefix so that (case-insensitive) environment variables can be scoped, e.g. PREF_INTERVAL=200.
# Also support camelCase names for backwards compatibility, as config files used to contain a mix of both styles.
to_snake_or_camel = AliasGenerator(
    validation_alias=lambda field_name: AliasChoices(f"PREF_{field_name}", to_camel(field_name), field_name)
)

# Support "ENABLED" / "DISABLED" in addition to true / false for backwards compatibility.
CompatBool = Annotated[
    bool,
    BeforeValidator(func=lambda val: val == "ENABLED" if val in ("ENABLED", "DISABLED") else val),
]


class YamlConfigLoadException(Exception): ...


class Config(BaseSettings):
    model_config = SettingsConfigDict(
        alias_generator=to_snake_or_camel, extra="ignore", json_schema_extra={"additionalProperties": False}
    )

    # Settings
    interval: int = Field(60, ge=60)
    data_store_path: str = "/data"

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        # Give env variables higher priority than constructor args. (which come from the config file)
        return env_settings, init_settings, dotenv_settings, file_secret_settings

    def reload_with_yaml_config(self, yaml_config: bytes) -> None:
        """
        Takes the contents of a yaml file, parses it and applies through in-place reloading:
        https://docs.pydantic.dev/latest/concepts/pydantic_settings/#in-place-reloading
        """
        try:
            config_data = yaml.safe_load(yaml_config) or {}
            self.__init__(**config_data)
        except Exception as e:
            raise YamlConfigLoadException(e) from e

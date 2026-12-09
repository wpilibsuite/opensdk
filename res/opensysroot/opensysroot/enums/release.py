from enum import Enum


class Release(Enum):
    # Debian
    TRIXIE = "trixie"

    # SystemCore
    RELEASE_269 = "2027.1.0-beta-release-269"

    def __str__(self):
        return self.value

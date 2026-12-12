from enum import Enum


class Release(Enum):
    # Debian
    TRIXIE = "trixie"

    # SystemCore
    RELEASE_270 = "2027.1.0-beta-release-270"

    def __str__(self):
        return self.value

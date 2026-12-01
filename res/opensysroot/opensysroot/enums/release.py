from enum import Enum


class Release(Enum):
    # Debian
    TRIXIE = "trixie"

    # SystemCore
    RELEASE_220 = "220"

    def __str__(self):
        return self.value

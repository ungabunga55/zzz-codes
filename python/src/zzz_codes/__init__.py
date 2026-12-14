"""Zenless Zone Zero redemption codes from the free zenlesscodes.com API.

No key and no dependencies. The data is CC BY 4.0: credit zenlesscodes.com with a link.

    >>> import zzz_codes
    >>> for c in zzz_codes.get_active_codes():
    ...     print(c.code, c.rewards)
"""

from __future__ import annotations

import json
import re
import time
import urllib.request
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Optional
from urllib.parse import quote

__version__ = "1.0.0"
__all__ = [
    "API_URL",
    "REDEEM_URL",
    "DEFAULT_MAX_AGE",
    "ActiveCode",
    "ExpiredCode",
    "Codes",
    "Verified",
    "get_codes",
    "get_active_codes",
    "get_expired_codes",
    "redeem_url",
    "parse",
    "clear_cache",
]

API_URL = "https://zenlesscodes.com/api/codes"
REDEEM_URL = "https://zenless.hoyoverse.com/redemption"

#: The API asks clients to check at most once every few minutes, so answers are kept this many seconds.
DEFAULT_MAX_AGE = 300.0

_USER_AGENT = f"zzz-codes-python/{__version__} (+https://zenlesscodes.com)"
_cache: dict[str, tuple[float, "Codes"]] = {}


@dataclass(frozen=True)
class Verified:
    """A successful test redemption on a real account."""

    at: str
    server: str


@dataclass(frozen=True)
class ActiveCode:
    code: str
    #: For example "Polychrome ×60, Denny ×6,666"
    rewards: str
    polychromes: int
    #: YYYY-MM-DD, the day the code was first seen
    discovered_date: Optional[str]
    #: ISO time or date, only when a source states it
    expires_at: Optional[str]
    #: Servers the code is limited to; empty means every server
    regions: tuple[str, ...]
    verified: Optional[Verified]
    sources: tuple[str, ...]

    @property
    def redeem_url(self) -> str:
        """Official redemption page with the code filled in."""
        return redeem_url(self.code)

    def works_on(self, region: str) -> bool:
        return not self.regions or region in self.regions


@dataclass(frozen=True)
class ExpiredCode:
    code: str
    rewards: str
    polychromes: int
    discovered_date: Optional[str]
    expired_date: Optional[str]
    sources: tuple[str, ...]


@dataclass(frozen=True)
class Codes:
    active: tuple[ActiveCode, ...]
    expired: tuple[ExpiredCode, ...]
    total_polychromes: int
    updated_at: Optional[datetime]


def redeem_url(code: str) -> str:
    """Official redemption page with the code filled in."""
    return f"{REDEEM_URL}?code={quote(code, safe='')}"


def _clean_rewards(rewards: Any) -> str:
    # "Polychrome, ×50, Denny, ×6,666" -> "Polychrome ×50, Denny ×6,666"
    return re.sub(r",\s*(×\s?\d)", r" \1", str(rewards or "")).strip()


def _active(c: dict[str, Any]) -> ActiveCode:
    v = c.get("verified")
    return ActiveCode(
        code=c["code"],
        rewards=_clean_rewards(c.get("rewards")),
        polychromes=int(c.get("polychromes") or 0),
        discovered_date=c.get("discovered_date"),
        expires_at=c.get("expires_at") or c.get("expires_date"),
        regions=tuple(c.get("regions") or ()),
        verified=Verified(at=v.get("at", ""), server=v.get("server", "")) if v else None,
        sources=tuple(c.get("sources") or ()),
    )


def _expired(c: dict[str, Any]) -> ExpiredCode:
    return ExpiredCode(
        code=c["code"],
        rewards=_clean_rewards(c.get("rewards")),
        polychromes=int(c.get("polychromes") or 0),
        discovered_date=c.get("discovered_date"),
        expired_date=c.get("expired_date"),
        sources=tuple(c.get("sources") or ()),
    )


def parse(raw: Any) -> Codes:
    """Turn a raw API answer (the decoded JSON) into a :class:`Codes` object."""
    if not isinstance(raw, dict) or not isinstance(raw.get("codes"), list):
        raise ValueError("zzz-codes: unexpected API answer (no `codes` list)")
    active = tuple(_active(c) for c in raw["codes"])
    updated = None
    if raw.get("timestamp"):
        try:
            updated = datetime.fromisoformat(raw["timestamp"])
        except ValueError:
            updated = None
    total = raw.get("total_polychromes")
    return Codes(
        active=active,
        expired=tuple(_expired(c) for c in raw.get("expired") or ()),
        total_polychromes=int(total) if total is not None else sum(c.polychromes for c in active),
        updated_at=updated,
    )


def get_codes(*, max_age: float = DEFAULT_MAX_AGE, url: str = API_URL, timeout: float = 15.0) -> Codes:
    """Fetch every active and expired code.

    ``max_age`` is how long a cached answer is reused, in seconds (0 always fetches).
    """
    hit = _cache.get(url)
    if hit and max_age > 0 and time.monotonic() - hit[0] < max_age:
        return hit[1]
    request = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": _USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310 (fixed https URL)
        data = parse(json.load(response))
    _cache[url] = (time.monotonic(), data)
    return data


def get_active_codes(region: Optional[str] = None, **options: Any) -> tuple[ActiveCode, ...]:
    """Codes that work right now.

    Pass ``region`` ("America", "Europe", "Asia" or "TW/HK/MO") to leave out codes limited to other servers.
    """
    active = get_codes(**options).active
    if not region:
        return active
    return tuple(c for c in active if c.works_on(region))


def get_expired_codes(**options: Any) -> tuple[ExpiredCode, ...]:
    """The archive of expired codes, newest first."""
    return get_codes(**options).expired


def clear_cache() -> None:
    """Forget cached answers."""
    _cache.clear()

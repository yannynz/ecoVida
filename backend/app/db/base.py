from __future__ import annotations

from .contracts import TableDefinition
from .models.analysis import ANALYSIS_TABLE
from .models.onboarding import USER_ONBOARDING_TABLE
from .models.refresh_token import REFRESH_TOKEN_TABLE
from .models.report import REPORT_TABLE
from .models.user import USER_TABLE


TABLE_DEFINITIONS = (
    USER_TABLE,
    REFRESH_TOKEN_TABLE,
    USER_ONBOARDING_TABLE,
    ANALYSIS_TABLE,
    REPORT_TABLE,
)

REQUIRED_TABLES = tuple(table.name for table in TABLE_DEFINITIONS)
TABLE_COLUMNS = {table.name: table.columns for table in TABLE_DEFINITIONS}

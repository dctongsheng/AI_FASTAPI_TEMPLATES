from typing import Optional
from app.core.config import get_settings

class CommonQueryParams:
    """
    通用查询参数
    """
    def __init__(
        self,
        page: int = 1,
        page_size: int = 20,
        search: Optional[str] = None,
        sort_by: Optional[str] = None,
        sort_order: Optional[str] = "asc"
    ):
        settings_obj = get_settings()

        # 限制 page_size 范围
        if page_size < 1:
            page_size = 1
        if page_size > settings_obj.MAX_PAGE_SIZE:
            page_size = settings_obj.MAX_PAGE_SIZE

        # 计算偏移量
        self.skip = (page - 1) * page_size
        self.limit = page_size
        self.page = page
        self.page_size = page_size
        self.search = search
        self.sort_by = sort_by
        self.sort_order = sort_order if sort_order in ["asc", "desc"] else "asc"

from keevee.engine.basic import Entry
from keevee.utils import Ok


def unwrap_entry(xdata: Entry | Ok[Entry]):
    if isinstance(xdata, Ok):
        xdata = xdata.unwrap()
    if xdata.kind == "integer":
        return xdata.value
    if xdata.kind == "float":
        return xdata.value
    if xdata.kind == "blob":
        assert isinstance(xdata.value, bytes)
        return [xdata]
    return [xdata]

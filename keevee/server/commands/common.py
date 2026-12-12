from keevee.engine.basic import Entry


def unwrap_entry(xdata: Entry):
    if xdata.kind == "integer":
        return xdata.value
    if xdata.kind == "float":
        return xdata.value
    if xdata.kind == "blob":
        assert isinstance(xdata.value, bytes)
        return [xdata]
    return [xdata]

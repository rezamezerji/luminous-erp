from django.forms import widgets


class BooleanRadioSelect(widgets.RadioSelect):
    def __init__(self, attrs=None):
        super().__init__(attrs, choices=((True, "فعال"), (False, "غیر فعال")))


class BooleanSelect(widgets.Select):
    def __init__(self, attrs=None):
        super().__init__(attrs, choices=((True, "فعال"), (False, "غیر فعال")))


class BooleanSelect_IsDeleted(widgets.Select):
    def __init__(self, attrs=None):
        super().__init__(
            attrs, choices=((True, "حذف منطقی شده"), (False, "حذف منطقی نشده"))
        )


class BooleanSelect_RezerveGhaza(widgets.Select):
    def __init__(self, attrs=None):
        super().__init__(attrs, choices=((True, "رزور شده"), (False, "رزور نشده")))

from django.contrib import admin

# =============================================================================
APP_ORDER = [
    #
    "St_Hr",
    "St_BasicInformation",
    "App_Settings",
]
# =============================================================================
MODEL_ORDER = {
    "St_Hr": [
        "Personnel",
    ],
    #
    "St_BasicInformation": [
        "EmploymentStatus",
        "EmploymentType",
        "PersonnelCategory",
        "WorkPlaces",
        "Job",
        "Position",
        "WorkShift",
        #
        "GeographicDivision",
        #
        "FamilyRelationship",
        #
        "BasicInsuranceStatus",
        "SupplementaryInsuranceStatus",
        "LifeAndAccidentInsuranceStatus",
        #
        "GraduationStatus",
        "EducationLevel",
        "EducationGroup",
        "EducationField",
        "EducationInstitutionType",
        "EducationInstitution",
    ],
    #
    #
    "App_Settings": [
        "UserProxy",
        "GroupProxy",
        "QuoteOfDay",
        "StaticStrings",
    ],
    #
}

# =============================================================================

_original_get_app_list = admin.site.get_app_list


def _patched_get_app_list(request, app_label=None):
    if app_label:
        return _original_get_app_list(request, app_label)  # type: ignore

    app_list = _original_get_app_list(request)

    if APP_ORDER:
        app_priority = {label: i for i, label in enumerate(APP_ORDER)}
        default_priority = len(APP_ORDER)

        def app_sort_key(app):
            return app_priority.get(app["app_label"], default_priority)

        app_list.sort(key=app_sort_key)

    for app in app_list:
        models = app["models"]
        if app["app_label"] in MODEL_ORDER:
            order = MODEL_ORDER[app["app_label"]]
            model_priority = {name: i for i, name in enumerate(order)}
            default_priority = len(order)

            def model_sort_key(model):
                return model_priority.get(model["object_name"], default_priority)

            models.sort(key=model_sort_key)

    return app_list


admin.site.get_app_list = _patched_get_app_list
# =============================================================================

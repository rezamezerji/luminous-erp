# --- St_Infrastructure\models.py

from typing import Iterator

from django.db import models

from App_Settings.models import ForeignKeyEntityMixin


class AshkhasHoghoghi(ForeignKeyEntityMixin, models.Model):
    Parent = models.ForeignKey(
        "self",
        on_delete=models.DO_NOTHING,
        limit_choices_to={
            "Status": True,
            "IsDeleted": False,
        },
        null=True,
        blank=True,
        verbose_name="پدر سلسله مراتبی",
        related_name="AshkhasHoghoghi_Parent",
    )

    def _iter_hierarchy(self) -> Iterator["AshkhasHoghoghi"]:
        """
        Iterate over this object and its ancestors.

        A visited set prevents infinite loops if invalid circular
        parent relationships exist in the database.
        """
        current = self
        seen: set[tuple[str, object]] = set()

        while current is not None:
            if current.pk is not None:
                key = ("pk", current.pk)
            else:
                key = ("object", id(current))

            if key in seen:
                break

            seen.add(key)
            yield current

            current = current.Parent

    @property
    def depth(self) -> int:
        """
        Return the number of ancestors.

        Root-level objects have depth 0.
        """
        return max(
            sum(1 for _ in self._iter_hierarchy()) - 1,
            0,
        )

    class Meta(ForeignKeyEntityMixin.Meta):
        ordering = ("Code",)
        verbose_name = "اشخاص حقوقی"
        verbose_name_plural = "اشخاص حقوقی"

    def __str__(self) -> str:
        """
        Return the full hierarchical title.

        Example:
            Company
            Company - Department
            Company - Department - Unit
        """
        titles = [obj.Title for obj in self._iter_hierarchy() if obj.Title]

        return " - ".join(reversed(titles))

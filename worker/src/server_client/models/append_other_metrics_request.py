from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.append_other_metrics_request_other_metrics import (
        AppendOtherMetricsRequestOtherMetrics,
    )


T = TypeVar("T", bound="AppendOtherMetricsRequest")


@_attrs_define
class AppendOtherMetricsRequest:
    """その他のメトリクスの追記リクエスト
    既存キーと重複するメトリクスは追記できない

        Attributes:
            other_metrics (AppendOtherMetricsRequestOtherMetrics): 追記するメトリクス
    """

    other_metrics: AppendOtherMetricsRequestOtherMetrics
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        other_metrics = self.other_metrics.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "other_metrics": other_metrics,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.append_other_metrics_request_other_metrics import (
            AppendOtherMetricsRequestOtherMetrics,
        )

        d = dict(src_dict)
        other_metrics = AppendOtherMetricsRequestOtherMetrics.from_dict(
            d.pop("other_metrics")
        )

        append_other_metrics_request = cls(
            other_metrics=other_metrics,
        )

        append_other_metrics_request.additional_properties = d
        return append_other_metrics_request

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties

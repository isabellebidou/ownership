import { registry } from "@web/core/registry";
import { BadgeField, badgeField } from "@web/views/fields/badge/badge_field";

export class GradeBadgeField extends BadgeField {
    get badgeClass() {
        const grade = this.props.record.data[this.props.name];
        return `o_take_ownership_grade o_take_ownership_grade_${grade}`;
    }
}

registry.category("fields").add("take_ownership_grade_badge", {
    ...badgeField,
    component: GradeBadgeField,
    supportedTypes: ["selection"],
    supportedOptions: [],
});

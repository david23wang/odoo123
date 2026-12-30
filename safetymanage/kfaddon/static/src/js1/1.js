/** @odoo-module **/
import { patch } from "@web/core/utils/patch";
import { _t } from "@web/core/l10n/translation";
import { download } from "@web/core/network/download";
import { ListController } from "@web/views/list/list_controller";

patch(ListController.prototype, {
    getStaticActionMenuItems() {
        const items = super.getStaticActionMenuItems();
        items.exportWord = {
            isAvailable: () => this.isExportEnable,
            sequence: 15,                     // 排在 Export(10) 后面
            icon: "download",
            description: _t("Export Word"),
            callback: () => this._exportWord(),
        };
        return items;
    },

    async _exportWord() {
        const root = this.model.root;
        const selectedIds = root.selection.map((r) => r.resId);
        const useSelection = !root.isDomainSelected && selectedIds.length > 0;

        await download({
            url: "/kfaddon/export/docx",
            data: {
                model: root.resModel,
                ids: JSON.stringify(useSelection ? selectedIds : false),
                domain: JSON.stringify(useSelection ? [] : root.domain),
                context: JSON.stringify(root.context),
            },
        });
    },
});

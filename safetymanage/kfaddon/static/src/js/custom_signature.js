/** @odoo-module **/
import { registry } from "@web/core/registry";
import { SignatureViewer } from "@web/core/signature/signature_viewer";   // 改这里
import { SignatureField, signatureField } from "@web/views/fields/signature/signature_field";

export class CustomSignatureViewer extends SignatureViewer {
    static template = "kfaddon.CustomSignatureViewer";
}

export class CustomSignatureField extends SignatureField {
    static components = {
        ...SignatureField.components,
        SignatureViewer: CustomSignatureViewer,
    };
}

registry.category("fields").add("custom_signature", {
    ...signatureField,
    component: CustomSignatureField,
});

frappe.listview_settings["COPIER Orden de Servicio"] = {
    onload(listview) {
        listview.page.add_inner_button(__("Buscar folio"), () => {
            frappe.prompt(
                { fieldname: "folio", fieldtype: "Data", label: __("Folio"), reqd: 1 },
                ({ folio }) => {
                    frappe.set_route("Form", "COPIER Orden de Servicio", folio.trim());
                },
                __("Escanea o escribe el folio"),
                __("Abrir orden")
            );
        });
    },
};

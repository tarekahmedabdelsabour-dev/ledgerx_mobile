frappe.pages["mobile-app-downloads"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({ parent: wrapper, title: __("Mobile Apps"), single_column: true });
	const $body = $('<div class="lxm"></div>').appendTo(page.main);
	const esc = (v) => frappe.utils.escape_html(v == null ? "" : String(v));
	let ready = false;

	const render = (data) => {
		const server = data.server || {};
		let html = "";

		html += `<div class="lxm-card lxm-server">
			<div class="lxm-server-text">
				<div class="lxm-label">${esc(__("Server Address"))}</div>
				${server.url
					? `<div class="lxm-url" dir="ltr">${esc(server.url)}</div>
					   <button type="button" class="btn btn-default btn-sm lxm-copy">${esc(__("Copy"))}</button>`
					: ""}
				<p class="lxm-hint">${esc(__("Type this address in each app the first time you open it, or scan the code."))}</p>
				${server.notice ? `<div class="alert alert-warning lxm-notice" data-kind="${esc(server.notice_kind)}">${esc(server.notice)}</div>` : ""}
			</div>
			${server.qr ? `<div class="lxm-qr" aria-label="${esc(__("Server Address"))}">${server.qr}</div>` : ""}
		</div>`;

		if (!data.apps || !data.apps.length) {
			html += `<div class="lxm-card lxm-empty">${esc(__("No apps are switched on. Open Mobile Apps Settings and tick Show on the apps you want."))}</div>`;
		} else {
			html += '<div class="lxm-grid">';
			for (const app of data.apps) {
				html += `<div class="lxm-card lxm-app" data-key="${esc(app.key)}">
					<div class="lxm-app-head">
						<h5>${esc(__(app.title))}</h5>
						<p>${esc(__(app.audience))}</p>
						${app.role_hint ? `<p class="lxm-need">${esc(__("Needs"))}: ${esc(__(app.role_hint))}</p>` : ""}
						<a class="btn btn-primary btn-sm" href="${esc(app.download_url)}" rel="noopener" download>${esc(__("Download"))}</a>
					</div>
					<div class="lxm-qr lxm-qr-small">${app.qr}<div class="lxm-caption">${esc(__("Scan with the phone camera"))}</div></div>
				</div>`;
			}
			html += "</div>";
		}

		html += `<div class="lxm-card lxm-steps"><div class="lxm-label">${esc(__("Install steps"))} · ${esc(__("Android phones only"))}</div>
			<ol>${(data.steps || []).map((s) => `<li>${esc(s)}</li>`).join("")}</ol>
			<p class="lxm-hint">${esc(__("iPhones cannot install these files. On an iPhone, open the site in Safari and choose Add to Home Screen."))}</p>
			<p class="lxm-hint">${esc(__("If the download says Not Found, no build has been published yet. Run Build Android apps in the Actions tab of the ledgerx_mobile repository on GitHub."))}</p>
		</div>`;

		$body.html(html);
		ready = true;
		$body.find(".lxm-copy").on("click", () => frappe.utils.copy_to_clipboard(server.url));
		page.clear_primary_action();
		if (data.can_edit) {
			page.set_primary_action(__("Open Settings"), () => frappe.set_route("Form", "Mobile Apps Settings"));
		}
	};

	const load = () => {
		frappe.call({
			method: "ledgerx_mobile.api.get_apps",
			args: { server_url: window.location.origin },
			callback: (r) => r.message && render(r.message),
			error: () => $body.html(`<div class="lxm-card lxm-empty">${esc(__("The page could not be loaded."))}</div>`),
		});
	};

	load();
	page.add_inner_button(__("Refresh"), load);

	// Coming back to the page (after editing the settings, say) shows the current data, not what was cached
	// when the page was first built. The first show is skipped: the load above is already on its way.
	frappe.pages["mobile-app-downloads"].on_page_show = function () {
		if (ready) load();
	};
};

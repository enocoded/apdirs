import gi

gi.require_version("Gdk", "4.0")
gi.require_version("Gtk", "4.0")
from gi.repository import Gdk, GLib, Gtk
from src.bookmarks import is_excluded_agency_name, normalize_agency_bookmarks
from src import style


class ApdirsGui:
    def __init__(self):
        style.initialize()

    def _create_dialog(self, title, width, height):
        return style.create_window(title, width, height)

    def _run_modal_window(self, dialog):
        loop = GLib.MainLoop()

        def on_close_request(_dialog):
            loop.quit()
            return False

        key_controller = Gtk.EventControllerKey()
        key_controller.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
        key_controller.connect(
            "key-pressed",
            lambda *args: self._on_key_pressed(dialog, args[1]),
        )
        dialog.add_controller(key_controller)
        dialog.connect("close-request", on_close_request)
        dialog.present()
        loop.run()

    def _on_key_pressed(self, dialog, keyval):
        if keyval == Gdk.KEY_Escape:
            dialog.close()
            return True

        if keyval in (Gdk.KEY_Return, Gdk.KEY_KP_Enter, Gdk.KEY_ISO_Enter):
            return dialog.activate_default()

        return False

    def _show_popup(self, message, is_error=False):
        # In GTK 4.10+, Gtk.AlertDialog is the native way to show alerts/popups
        # Fallback implementation using a standard modal Gtk.Window template for broad compatibility:
        dialog = self._create_dialog(style.APP_TITLE, 380, 180)

        box = style.create_content_box(spacing=style.FORM_SPACING, popup=True)
        dialog.set_child(box)

        heading_text = "Error" if is_error else "Success"
        box.append(style.create_heading(heading_text))

        lbl_msg = Gtk.Label(label=message, wrap=True)
        lbl_msg.set_xalign(0)
        box.append(lbl_msg)

        btn_box = style.create_button_row()
        box.append(btn_box)
        btn_ok = style.create_button(
            "OK", primary=not is_error, destructive=is_error
        )
        btn_ok.connect("clicked", lambda *_: dialog.close())
        btn_box.append(btn_ok)
        dialog.set_default_widget(btn_ok)

        self._run_modal_window(dialog)

    def prompt_new_project(self, agency_bookmarks=None):
        agency_workspace = agency_bookmarks is not None
        dialog = self._create_dialog(
            "New Project",
            440 if agency_workspace else 400,
            560 if agency_workspace else 340,
        )

        main_box = style.create_content_box(spacing=style.FORM_SPACING)
        dialog.set_child(main_box)

        main_box.append(style.create_heading("Create New Project"))

        type_heading = Gtk.Label(label="Project type:")
        type_heading.set_xalign(0)
        main_box.append(type_heading)

        type_row = style.create_option_row()
        main_box.append(type_row)

        archviz_radio = Gtk.CheckButton(label="Archviz")
        archviz_radio.set_active(True)
        type_row.append(archviz_radio)

        cad_radio = Gtk.CheckButton(label="CAD")
        cad_radio.set_group(archviz_radio)
        type_row.append(cad_radio)

        bookmark_scroller = None
        bookmark_tags = None
        if agency_workspace:
            manage_button = Gtk.Button(label="Manage")
            manage_button.add_css_class(style.BOOKMARK_MANAGE_STYLE_CLASS)
            manage_button.set_tooltip_text("Manage agency names")
            type_row.append(manage_button)

            bookmark_heading = Gtk.Label(label="Bookmarked companies")
            bookmark_heading.set_xalign(0)
            main_box.append(bookmark_heading)

            bookmark_scroller = Gtk.ScrolledWindow()
            bookmark_scroller.set_policy(
                Gtk.PolicyType.AUTOMATIC,
                Gtk.PolicyType.NEVER,
            )
            bookmark_scroller.set_min_content_height(50)
            bookmark_scroller.set_max_content_height(50)
            bookmark_scroller.set_size_request(400, 50)
            bookmark_scroller.set_min_content_width(400)
            bookmark_scroller.set_max_content_width(400)
            bookmark_scroller.set_propagate_natural_width(False)
            bookmark_scroller.set_hexpand(True)
            main_box.append(bookmark_scroller)

            bookmark_tags = Gtk.Box(
                orientation=Gtk.Orientation.HORIZONTAL,
                spacing=4,
            )
            bookmark_tags.set_valign(Gtk.Align.CENTER)
            bookmark_scroller.set_child(bookmark_tags)

        entry_client = Gtk.Entry()
        if agency_workspace:
            entry_client.set_placeholder_text("Agency or company name")
            entry_client.set_hexpand(True)
            company_row = Gtk.Box(
                orientation=Gtk.Orientation.HORIZONTAL,
                spacing=style.BUTTON_SPACING,
            )
            company_row.append(entry_client)

            clear_button = Gtk.Button(label="×")
            clear_button.add_css_class(style.CLEAR_COMPANY_STYLE_CLASS)
            clear_button.set_size_request(32, 32)
            clear_button.set_tooltip_text("Clear company name")
            clear_button.set_sensitive(False)
            clear_button.connect("clicked", lambda *_: entry_client.set_text(""))
            clear_motion = Gtk.EventControllerMotion()
            clear_motion.connect(
                "enter",
                lambda *_: clear_button.add_css_class("destructive-action"),
            )
            clear_motion.connect(
                "leave",
                lambda *_: clear_button.remove_css_class("destructive-action"),
            )
            clear_button.add_controller(clear_motion)
            entry_client.connect(
                "changed",
                lambda entry: clear_button.set_sensitive(
                    bool(entry.get_text())
                ),
            )
            company_row.append(clear_button)
            main_box.append(company_row)
        else:
            entry_client.set_placeholder_text("Client Name (e.g., abc-company)")
            main_box.append(entry_client)

        entry_project = Gtk.Entry()
        entry_project.set_placeholder_text("Project Slug (e.g., modern-interior)")
        main_box.append(entry_project)

        btn_box = style.create_button_row()
        main_box.append(btn_box)

        btn_cancel = style.create_button("Cancel")
        btn_cancel.connect("clicked", lambda *_: dialog.close())
        btn_box.append(btn_cancel)

        result = {"client": None, "project": None, "project_type": None}

        def on_create(*_):
            c = entry_client.get_text().strip()
            p = entry_project.get_text().strip()
            if c and p:
                result["client"] = c
                result["project"] = p
                result["project_type"] = (
                    "archviz" if archviz_radio.get_active() else "cad"
                )
                dialog.close()
            else:
                self.show_error("Both client name and project slug are required.")

        btn_create = style.create_button("Create", primary=True)
        btn_create.connect("clicked", on_create)
        btn_box.append(btn_create)
        dialog.set_default_widget(btn_create)

        if agency_workspace:
            def render_bookmark_tags():
                child = bookmark_tags.get_first_child()
                while child is not None:
                    next_child = child.get_next_sibling()
                    bookmark_tags.remove(child)
                    child = next_child

                if not agency_bookmarks:
                    bookmark_tags.append(Gtk.Label(label="No saved names"))
                    return

                for name in agency_bookmarks:
                    label = Gtk.Label(label=name)
                    label.set_single_line_mode(True)
                    tag = Gtk.Button()
                    tag.set_child(label)
                    tag.add_css_class(style.BOOKMARK_TAG_STYLE_CLASS)
                    tag.set_size_request(-1, 20)
                    tag.set_valign(Gtk.Align.CENTER)
                    tag.set_margin_start(2)
                    tag.set_margin_end(2)
                    tag.set_tooltip_text(name)
                    tag.connect(
                        "clicked",
                        lambda *_args, company=name: select_bookmark(company),
                    )
                    bookmark_tags.append(tag)

            def select_bookmark(name):
                agency_bookmarks.remove(name)
                agency_bookmarks.insert(0, name)
                entry_client.set_text(name)
                render_bookmark_tags()

            def open_bookmark_manager(*_):
                updated_bookmarks = self.prompt_manage_agency_bookmarks(
                    agency_bookmarks
                )
                if updated_bookmarks is not None:
                    agency_bookmarks[:] = updated_bookmarks
                    render_bookmark_tags()

            def scroll_bookmarks(_controller, delta_x, delta_y):
                delta = delta_x if delta_x else delta_y
                adjustment = bookmark_scroller.get_hadjustment()
                lower = adjustment.get_lower()
                upper = max(
                    lower,
                    adjustment.get_upper() - adjustment.get_page_size(),
                )
                if delta == 0 or upper <= lower:
                    return False

                adjustment.set_value(
                    min(
                        upper,
                        max(lower, adjustment.get_value() + delta * 48),
                    )
                )
                return True

            manage_button.connect("clicked", open_bookmark_manager)
            scroll_controller = Gtk.EventControllerScroll.new(
                Gtk.EventControllerScrollFlags.BOTH_AXES
            )
            scroll_controller.connect("scroll", scroll_bookmarks)
            bookmark_scroller.add_controller(scroll_controller)
            render_bookmark_tags()

        entry_client.grab_focus()

        self._run_modal_window(dialog)

        return result["client"], result["project"], result["project_type"]

    def prompt_manage_agency_bookmarks(self, agency_bookmarks):
        dialog = self._create_dialog("Manage Agency Bookmarks", 420, 480)
        main_box = style.create_content_box(spacing=style.CONTENT_SPACING)
        dialog.set_child(main_box)
        main_box.append(style.create_heading("Manage Agency Bookmarks"))

        note = Gtk.Label(
            label="Saved agency names are available in agency-work projects.",
            wrap=True,
        )
        note.set_xalign(0)
        main_box.append(note)

        working_bookmarks = list(agency_bookmarks)
        bookmark_scroller = Gtk.ScrolledWindow()
        bookmark_scroller.set_vexpand(True)
        bookmark_scroller.set_hexpand(True)
        main_box.append(bookmark_scroller)

        bookmark_list = style.create_project_list()
        bookmark_scroller.set_child(bookmark_list)
        error_label = Gtk.Label()
        error_label.set_xalign(0)
        error_label.set_wrap(True)
        error_label.set_visible(False)
        main_box.append(error_label)

        def render_bookmarks():
            child = bookmark_list.get_first_child()
            while child is not None:
                next_child = child.get_next_sibling()
                bookmark_list.remove(child)
                child = next_child

            for name in working_bookmarks:
                row = Gtk.ListBoxRow()
                row_content = Gtk.Box(
                    orientation=Gtk.Orientation.HORIZONTAL,
                    spacing=style.BUTTON_SPACING,
                )
                row_content.set_margin_start(8)
                row_content.set_margin_end(8)
                row_content.set_margin_top(4)
                row_content.set_margin_bottom(4)
                label = Gtk.Label(label=name, xalign=0)
                label.set_hexpand(True)
                row_content.append(label)

                remove_button = Gtk.Button(label="Remove")
                remove_button.add_css_class("destructive-action")
                remove_button.connect(
                    "clicked",
                    lambda *_args, bookmark=name: remove_bookmark(bookmark),
                )
                row_content.append(remove_button)
                row.set_child(row_content)
                bookmark_list.append(row)

        def remove_bookmark(name):
            working_bookmarks.remove(name)
            render_bookmarks()

        add_row = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL,
            spacing=style.BUTTON_SPACING,
        )
        main_box.append(add_row)
        name_entry = Gtk.Entry()
        name_entry.set_placeholder_text("Agency or company name")
        name_entry.set_hexpand(True)
        add_row.append(name_entry)

        def add_bookmark(*_):
            name = name_entry.get_text().strip()
            error = None
            if not name:
                error = "Enter an agency or company name."
            elif is_excluded_agency_name(name):
                error = "That placeholder name cannot be bookmarked."
            elif any(
                saved.casefold() == name.casefold()
                for saved in working_bookmarks
            ):
                error = "That agency or company is already bookmarked."

            if error:
                error_label.set_text(error)
                error_label.set_visible(True)
                return

            working_bookmarks.append(name)
            name_entry.set_text("")
            error_label.set_visible(False)
            render_bookmarks()

        add_button = Gtk.Button(label="Add")
        add_button.connect("clicked", add_bookmark)
        add_row.append(add_button)

        button_row = style.create_button_row()
        main_box.append(button_row)
        cancel_button = style.create_button("Cancel")
        cancel_button.connect("clicked", lambda *_: dialog.close())
        button_row.append(cancel_button)

        result = {"bookmarks": None}

        def save_bookmarks(*_):
            result["bookmarks"] = normalize_agency_bookmarks(
                working_bookmarks
            )
            dialog.close()

        save_button = style.create_button("Save", primary=True)
        save_button.connect("clicked", save_bookmarks)
        button_row.append(save_button)
        dialog.set_default_widget(save_button)

        render_bookmarks()
        self._run_modal_window(dialog)
        return result["bookmarks"]

    def prompt_select_workspace(self, workspaces):
        if not workspaces:
            return None

        dialog = self._create_dialog("Select Workspace", 400, 320)

        main_box = style.create_content_box()
        dialog.set_child(main_box)

        main_box.append(style.create_heading("Select Workspace"))

        workspace_list = style.create_project_list()
        for workspace in workspaces:
            row = Gtk.ListBoxRow()
            label = Gtk.Label(label=workspace, xalign=0)
            label.set_margin_start(12)
            label.set_margin_end(12)
            label.set_margin_top(10)
            label.set_margin_bottom(10)
            row.set_child(label)
            workspace_list.append(row)
        main_box.append(workspace_list)

        btn_box = style.create_button_row()
        main_box.append(btn_box)

        btn_cancel = style.create_button("Cancel")
        btn_cancel.connect("clicked", lambda *_: dialog.close())
        btn_box.append(btn_cancel)

        selected_workspace = [None]

        def on_select(*_):
            row = workspace_list.get_selected_row()
            if row:
                selected_workspace[0] = workspaces[row.get_index()]
            dialog.close()

        btn_select = style.create_button("Select", primary=True)
        btn_select.connect("clicked", on_select)
        btn_box.append(btn_select)
        dialog.set_default_widget(btn_select)

        workspace_list.connect(
            "row-activated",
            lambda _, row: (workspace_list.select_row(row), on_select()),
        )

        self._run_modal_window(dialog)

        return selected_workspace[0]

    def prompt_select_project(self, projects):
        if not projects:
            self.show_error("No ongoing projects found.")
            return None

        dialog = self._create_dialog("Select Ongoing Project", 400, 380)

        main_box = style.create_content_box()
        dialog.set_child(main_box)

        main_box.append(style.create_heading("Select Ongoing Project"))

        scrolled_window = Gtk.ScrolledWindow()
        scrolled_window.set_vexpand(True)
        scrolled_window.set_hexpand(True)
        scrolled_window.add_css_class("card")
        main_box.append(scrolled_window)

        project_list = style.create_project_list()
        for project in projects:
            row = Gtk.ListBoxRow()
            label = Gtk.Label(label=project, xalign=0)
            label.set_margin_start(12)
            label.set_margin_end(12)
            label.set_margin_top(10)
            label.set_margin_bottom(10)
            row.set_child(label)
            project_list.append(row)
        scrolled_window.set_child(project_list)

        btn_box = style.create_button_row()
        main_box.append(btn_box)

        btn_cancel = style.create_button("Cancel")
        btn_cancel.connect("clicked", lambda *_: dialog.close())
        btn_box.append(btn_cancel)

        selected_project = [None]

        def on_select(*_):
            row = project_list.get_selected_row()
            if row:
                selected_project[0] = projects[row.get_index()]
            dialog.close()

        btn_select = style.create_button("Select", primary=True)
        btn_select.connect("clicked", on_select)
        btn_box.append(btn_select)
        dialog.set_default_widget(btn_select)

        project_list.connect("row-activated", lambda _, row: (project_list.select_row(row), on_select()))

        self._run_modal_window(dialog)

        return selected_project[0]

    def prompt_target_and_label(self, production_target="02-production/ro"):
        dialog = self._create_dialog("Add Dated Folder", 400, 340)

        main_box = style.create_content_box()
        dialog.set_child(main_box)

        main_box.append(style.create_heading("Add Dated Folder"))

        target_heading = Gtk.Label(label="Select Target Directory:")
        target_heading.set_xalign(0)
        main_box.append(target_heading)

        inputs_radio = Gtk.CheckButton(label="01-inputs (includes subfolders & brief)")
        inputs_radio.set_active(True)
        main_box.append(inputs_radio)

        production_radio = Gtk.CheckButton(label=production_target)
        production_radio.set_group(inputs_radio)
        main_box.append(production_radio)

        deliverables_radio = Gtk.CheckButton(label="03-deliverables")
        deliverables_radio.set_group(inputs_radio)
        main_box.append(deliverables_radio)

        entry_label = Gtk.Entry()
        entry_label.set_placeholder_text("Optional Folder Label (e.g., client-revision)")
        main_box.append(entry_label)

        btn_box = style.create_button_row()
        main_box.append(btn_box)

        btn_cancel = style.create_button("Cancel")
        btn_cancel.connect("clicked", lambda *_: dialog.close())
        btn_box.append(btn_cancel)

        result = [None, None]

        def on_create(*_):
            if inputs_radio.get_active():
                target = "1"
            elif production_radio.get_active():
                target = "3"
            else:
                target = "2"
            lbl = entry_label.get_text().strip()
            result[0] = target
            result[1] = lbl
            dialog.close()

        btn_create = style.create_button("Create", primary=True)
        btn_create.connect("clicked", on_create)
        btn_box.append(btn_create)
        dialog.set_default_widget(btn_create)

        self._run_modal_window(dialog)

        return result[0], result[1]

    def show_success(self, message):
        self._show_popup(message)

    def show_error(self, message):
        self._show_popup(message, is_error=True)
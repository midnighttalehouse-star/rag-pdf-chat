import os
import sys

from nicegui import run, ui

from rag import DEFAULT_MODEL, RagSession

# The packaged (PyInstaller) executable always runs as a native window.
# Plain `python main.py` during development defaults to browser mode, so it
# can be driven by ordinary browser-automation tooling; set
# RAG_GUI_NATIVE=1 to force native mode without packaging.
NATIVE = getattr(sys, "frozen", False) or os.environ.get("RAG_GUI_NATIVE") == "1"


@ui.page("/")
def main_page():
    ui.colors(primary="#6d28d9")
    state = {"session": None}

    drawer = ui.left_drawer(value=True, bordered=True).classes("p-4 gap-3")

    with ui.header().classes("items-center justify-between px-4 py-2"):
        with ui.row().classes("items-center gap-2"):
            ui.button(icon="menu", on_click=drawer.toggle).props("flat round dense color=white")
            ui.icon("forum", size="28px")
            ui.label("Chat with your PDF").classes("text-xl font-semibold")
        dark = ui.dark_mode()
        ui.button(icon="dark_mode", on_click=dark.toggle).props("flat round dense color=white")

    with drawer:
        ui.label("Setup").classes("text-lg font-semibold")
        api_key_input = (
            ui.input("OpenRouter API key", password=True, password_toggle_button=True)
            .props("outlined dense")
            .classes("w-full")
        )
        ui.label("Get a free key at openrouter.ai/keys").classes("text-xs text-gray-500")
        model_input = (
            ui.input("Model", value=DEFAULT_MODEL).props("outlined dense").classes("w-full")
        )

        ui.separator()

        upload_spinner = ui.spinner(size="lg").classes("self-center")
        upload_spinner.visible = False

        status_label = ui.label("Upload a PDF to get started.").classes(
            "text-sm text-gray-600"
        )

        def reset_chat():
            state["session"] = None
            status_label.set_text("Upload a PDF to get started.")
            chat_column.clear()
            message_input.disable()
            send_button.disable()

        async def handle_upload(e):
            key = api_key_input.value.strip()
            if not key:
                ui.notify("Enter your OpenRouter API key first.", type="warning")
                return

            upload_spinner.visible = True
            status_label.set_text("Indexing document...")
            content = await e.file.read()
            filename = e.file.name

            try:
                session = await run.io_bound(
                    RagSession, content, key, model_input.value.strip() or DEFAULT_MODEL
                )
            except Exception as ex:  # noqa: BLE001 - surface any failure to the user
                ui.notify(f"Failed to index PDF: {ex}", type="negative")
                status_label.set_text("Upload a PDF to get started.")
                upload_spinner.visible = False
                return

            state["session"] = session
            upload_spinner.visible = False
            status_label.set_text(
                f'"{filename}" — {len(session.chunks)} chunk(s) from {session.page_count} page(s)'
            )
            chat_column.clear()
            with chat_column:
                ui.chat_message(
                    f'Loaded "{filename}". Ask me anything about it.',
                    name="Assistant",
                    sent=False,
                )
            message_input.enable()
            send_button.enable()

        ui.upload(
            label="Upload PDF",
            on_upload=handle_upload,
            auto_upload=True,
        ).props("accept=.pdf").classes("w-full")

        ui.button("New chat", icon="refresh", on_click=reset_chat).props(
            "outline"
        ).classes("w-full")

    with ui.column().classes("w-full max-w-3xl mx-auto flex-grow p-4 gap-2"):
        chat_column = ui.column().classes("w-full gap-1")

    async def send_message():
        question = message_input.value.strip()
        if not question or state["session"] is None:
            return
        message_input.set_value("")
        with chat_column:
            ui.chat_message(question, name="You", sent=True)
            with ui.chat_message(name="Assistant", sent=False) as reply:
                answer_label = ui.label("Thinking...")
        try:
            answer = await run.io_bound(state["session"].ask, question)
        except Exception as ex:  # noqa: BLE001 - surface any failure to the user
            answer = f"Error: {ex}"
        answer_label.set_text(answer)

    with ui.footer().classes("bg-transparent"):
        with ui.row().classes("w-full max-w-3xl mx-auto items-center gap-2 p-2"):
            message_input = (
                ui.input(placeholder="Ask a question about the document...")
                .props("outlined dense")
                .classes("flex-grow")
                .on("keydown.enter", send_message)
            )
            message_input.disable()
            send_button = ui.button(icon="send", on_click=send_message)
            send_button.disable()


if __name__ in {"__main__", "__mp_main__"}:
    import multiprocessing

    # Required so PyInstaller onefile builds don't re-launch the whole app
    # in each multiprocessing child process (which would fork-bomb on start).
    multiprocessing.freeze_support()

    from nicegui import native as nicegui_native

    ui.run(
        title="RAG PDF Chat",
        native=NATIVE,
        window_size=(1150, 820) if NATIVE else None,
        reload=False,
        port=nicegui_native.find_open_port() if NATIVE else 8765,
    )

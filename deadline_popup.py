
import tkinter as tk
from tkinter import messagebox
from datetime import datetime


# ============================================================
# ASK DEADLINES FOR ALL NEW ASSIGNMENTS
# ============================================================

def AskDeadlines(
    Assignments
):

    if not Assignments:

        return []


    Result = []


    # ========================================================
    # CREATE WINDOW
    # ========================================================

    Root = tk.Tk()

    Root.title(
        "Assignment Tracker"
    )

    Root.geometry(
        "720x760"
    )

    Root.minsize(
        620,
        600
    )

    Root.configure(
        bg="#111827"
    )

    Root.resizable(
        True,
        True
    )


    # ========================================================
    # HEADER
    # ========================================================

    Header = tk.Label(
        Root,
        text="NEW ASSIGNMENTS",
        font=("Helvetica", 22, "bold"),
        fg="white",
        bg="#111827"
    )

    Header.pack(
        pady=(25, 5)
    )


    Subtitle = tk.Label(
        Root,
        text=(
            f"{len(Assignments)} new assignment"
            + (
                "s"
                if len(Assignments) != 1
                else ""
            )
            + " detected"
        ),
        font=("Helvetica", 11),
        fg="#9ca3af",
        bg="#111827"
    )

    Subtitle.pack(
        pady=(0, 18)
    )


    # ========================================================
    # SCROLLABLE AREA
    # ========================================================

    ScrollArea = tk.Frame(
        Root,
        bg="#111827"
    )

    ScrollArea.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=(0, 10)
    )


    # ========================================================
    # CANVAS
    # ========================================================

    Canvas = tk.Canvas(
        ScrollArea,
        bg="#111827",
        highlightthickness=0,
        borderwidth=0
    )

    Canvas.pack(
        side="left",
        fill="both",
        expand=True
    )


    # ========================================================
    # SCROLLBAR
    # ========================================================

    Scrollbar = tk.Scrollbar(
        ScrollArea,
        orient="vertical",
        command=Canvas.yview
    )

    Scrollbar.pack(
        side="right",
        fill="y"
    )


    Canvas.configure(
        yscrollcommand=Scrollbar.set
    )


    # ========================================================
    # INNER FRAME
    # ========================================================

    MainFrame = tk.Frame(
        Canvas,
        bg="#111827"
    )


    CanvasWindow = Canvas.create_window(
        (0, 0),
        window=MainFrame,
        anchor="nw"
    )


    # ========================================================
    # UPDATE SCROLL REGION
    # ========================================================

    def UpdateScrollRegion(
        Event=None
    ):

        Canvas.configure(
            scrollregion=Canvas.bbox(
                "all"
            )
        )


    MainFrame.bind(
        "<Configure>",
        UpdateScrollRegion
    )


    # ========================================================
    # KEEP INNER FRAME SAME WIDTH AS CANVAS
    # ========================================================

    def UpdateCanvasWidth(
        Event
    ):

        Canvas.itemconfig(
            CanvasWindow,
            width=Event.width
        )


    Canvas.bind(
        "<Configure>",
        UpdateCanvasWidth
    )


    # ========================================================
    # MOUSE WHEEL
    # ========================================================

    def MouseWheel(
        Event
    ):

        Canvas.yview_scroll(
            int(
                -1 * (Event.delta / 120)
            ),
            "units"
        )


    Canvas.bind_all(
        "<MouseWheel>",
        MouseWheel
    )


    # ========================================================
    # LINUX / OTHER MOUSE WHEEL SUPPORT
    # ========================================================

    def ScrollUp(
        Event
    ):

        Canvas.yview_scroll(
            -1,
            "units"
        )


    def ScrollDown(
        Event
    ):

        Canvas.yview_scroll(
            1,
            "units"
        )


    Canvas.bind_all(
        "<Button-4>",
        ScrollUp
    )

    Canvas.bind_all(
        "<Button-5>",
        ScrollDown
    )


    Entries = []


    # ========================================================
    # CREATE ONE CARD FOR EACH ASSIGNMENT
    # ========================================================

    for Index, Assignment in enumerate(
        Assignments
    ):

        Batch = Assignment[
            "batch"
        ]

        AssignmentName = Assignment[
            "assignment_name"
        ]


        # ----------------------------------------------------
        # CARD
        # ----------------------------------------------------

        Card = tk.Frame(
            MainFrame,
            bg="#1f2937"
        )

        Card.pack(
            fill="x",
            pady=6,
            padx=5
        )


        # ----------------------------------------------------
        # BATCH
        # ----------------------------------------------------

        BatchLabel = tk.Label(
            Card,
            text=Batch,
            font=("Helvetica", 10),
            fg="#9ca3af",
            bg="#1f2937",
            anchor="w"
        )

        BatchLabel.pack(
            fill="x",
            padx=15,
            pady=(12, 2)
        )


        # ----------------------------------------------------
        # ASSIGNMENT
        # ----------------------------------------------------

        AssignmentLabel = tk.Label(
            Card,
            text=f"Assignment {AssignmentName}",
            font=("Helvetica", 13, "bold"),
            fg="white",
            bg="#1f2937",
            anchor="w"
        )

        AssignmentLabel.pack(
            fill="x",
            padx=15,
            pady=(0, 10)
        )


        # ----------------------------------------------------
        # DEADLINE LABEL
        # ----------------------------------------------------

        DeadlineLabel = tk.Label(
            Card,
            text="Deadline (DD-MM-YYYY)",
            font=("Helvetica", 10, "bold"),
            fg="white",
            bg="#1f2937",
            anchor="w"
        )

        DeadlineLabel.pack(
            fill="x",
            padx=15,
            pady=(0, 5)
        )


        # ----------------------------------------------------
        # DEADLINE ENTRY
        # ----------------------------------------------------

        DeadlineEntry = tk.Entry(
            Card,
            font=("Helvetica", 12),
            justify="center",
            width=18,
            relief="flat"
        )

        DeadlineEntry.pack(
            anchor="w",
            padx=15,
            pady=(0, 14),
            ipady=6
        )


        Entries.append(
            DeadlineEntry
        )


    # ========================================================
    # FIXED BOTTOM SECTION
    # ========================================================

    BottomFrame = tk.Frame(
        Root,
        bg="#111827"
    )

    BottomFrame.pack(
        fill="x",
        padx=20,
        pady=(0, 20)
    )


    # ========================================================
    # ASSIGNMENT COUNT
    # ========================================================

    CountLabel = tk.Label(
        BottomFrame,
        text=(
            f"{len(Assignments)} assignment"
            + (
                "s"
                if len(Assignments) != 1
                else ""
            )
            + " awaiting deadline"
        ),
        font=("Helvetica", 10),
        fg="#9ca3af",
        bg="#111827"
    )

    CountLabel.pack(
        pady=(0, 8)
    )


    # ========================================================
    # SAVE ALL DEADLINES
    # ========================================================

    def SaveAll():

        TemporaryResults = []


        for Index, Entry in enumerate(
            Entries
        ):

            DeadlineInput = (
                Entry
                .get()
                .strip()
            )


            try:

                DeadlineDate = datetime.strptime(
                    DeadlineInput,
                    "%d-%m-%Y"
                )


                Deadline = DeadlineDate.replace(
                    hour=23,
                    minute=59,
                    second=59
                )


                TemporaryResults.append(
                    Deadline.isoformat()
                )


            except ValueError:

                messagebox.showerror(
                    "Invalid Deadline",
                    "Invalid deadline for:\n\n"
                    f"Assignment "
                    f"{Assignments[Index]['assignment_name']}\n\n"
                    "Use:\n"
                    "DD-MM-YYYY\n\n"
                    "Example:\n"
                    "30-08-2026",
                    parent=Root
                )


                # ------------------------------------------------
                # Scroll to invalid assignment
                # ------------------------------------------------

                Root.update_idletasks()


                CardIndex = Index

                CardHeight = (
                    MainFrame.winfo_height()
                    / max(
                        len(Assignments),
                        1
                    )
                )


                if CardHeight > 0:

                    Canvas.yview_moveto(
                        (
                            CardIndex
                            * CardHeight
                        )
                        / max(
                            MainFrame.winfo_height(),
                            1
                        )
                    )


                Entries[Index].focus()

                return


        Result.extend(
            TemporaryResults
        )

        Root.destroy()


    # ========================================================
    # SAVE BUTTON
    # ========================================================

    SaveButton = tk.Button(
        BottomFrame,
        text="SAVE ALL DEADLINES",
        command=SaveAll,
        font=("Helvetica", 11, "bold"),
        fg="white",
        bg="#2563eb",
        activebackground="#1d4ed8",
        activeforeground="white",
        relief="flat",
        cursor="hand2",
        padx=30,
        pady=10
    )

    SaveButton.pack()


    # ========================================================
    # ENTER KEY
    # ========================================================

    Root.bind(
        "<Return>",
        lambda Event: SaveAll()
    )


    # ========================================================
    # WINDOW CLOSE
    # ========================================================

    def CloseWindow():

        Result.clear()

        Root.destroy()


    Root.protocol(
        "WM_DELETE_WINDOW",
        CloseWindow
    )


    # ========================================================
    # CLEANUP MOUSE EVENTS
    # ========================================================

    def Cleanup():

        try:

            Canvas.unbind_all(
                "<MouseWheel>"
            )

            Canvas.unbind_all(
                "<Button-4>"
            )

            Canvas.unbind_all(
                "<Button-5>"
            )

        except Exception:

            pass


        Root.destroy()


    Root.protocol(
        "WM_DELETE_WINDOW",
        Cleanup
    )


    # ========================================================
    # SHOW WINDOW
    # ========================================================

    Root.update_idletasks()


    ScreenWidth = Root.winfo_screenwidth()

    ScreenHeight = Root.winfo_screenheight()


    WindowWidth = min(
        720,
        ScreenWidth - 80
    )

    WindowHeight = min(
        760,
        ScreenHeight - 100
    )


    PositionX = (
        ScreenWidth - WindowWidth
    ) // 2

    PositionY = (
        ScreenHeight - WindowHeight
    ) // 2


    Root.geometry(
        f"{WindowWidth}x{WindowHeight}"
        f"+{PositionX}+{PositionY}"
    )


    # ========================================================
    # FOCUS FIRST DEADLINE
    # ========================================================

    if Entries:

        Entries[0].focus()


    # ========================================================
    # START GUI
    # ========================================================

    Root.mainloop()


    # ========================================================
    # RETURN RESULTS
    # ========================================================

    if len(Result) != len(
        Assignments
    ):

        return []


    return Result


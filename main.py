"""Alarm-clock fifth-snooze one-liner entry.

The brief asks for the funniest one-line text an alarm clock would
send after being snoozed for the fifth time.  The joke needs to land
in a single line, under the competition's character gate, and it
needs a specific, relatable detail rather than a generic complaint
about mornings.

How the line is built
---------------------
First, the voice.  An alarm clock that texts you is not a neutral
machine any more; by the fifth snooze it has become a long-suffering
colleague.  It has watched the same negotiation play out four times
already: the alarm rings, a hand emerges from the blanket, the
snooze button gets slapped, and the room goes quiet again.  A fifth
snooze is the moment patience runs out, so the clock stops asking
politely and starts acting on its own initiative.

Second, the escalation.  The first four snoozes are private.  Nobody
else knows.  The fifth one, in this joke, is where the clock drags
a third party into the situation: the 9 a.m. meeting.  That is the
turn that makes it a text rather than a grumble.  The clock is no
longer talking to the sleeper; it is reporting on the sleeper to
the people who are about to be stood up.

Third, the specific detail.  The blanket is the whole reason for
the snoozing.  It is warm, it is heavy, and leaving it means cold
floor and cold air.  Framing the blanket as a committed
relationship turns a lazy choice into a romantic betrayal of the
meeting, which is funnier than simply saying someone overslept.
"Committed relationship" also quietly echoes the promises made the
night before -- "I will get up early, I will be a new person" --
and shows exactly where that commitment actually went.

Fourth, the punchline placement.  The line is structured like a
real text message: a short announcement, then the quoted message
itself.  The funniest words sit at the very end, inside the quote,
so the reader finishes on "committed relationship with the blanket
now" rather than trailing off into explanation.  Nothing after the
punchline dilutes it.

What was avoided
----------------
Generic morning humour was avoided on purpose.  Lines about coffee,
hating Mondays, or wanting five more minutes could belong to any
alarm on any day.  The fifth snooze is a precise moment, so the
line names it directly: "That's snooze five."  Counting the snoozes
also gives the clock a personality -- it has been keeping score,
and it wants the sleeper to know it.

All-caps shouting was avoided too.  A clock that screams is the
obvious choice; a clock that calmly texts your meeting is the
funnier and more threatening one.  The deadpan tone makes the
betrayal feel administrative, as if this is simply the next step
in a procedure the sleeper triggered themselves.

Length discipline
-----------------
The gate for this competition is 1 to 139 characters, so the line
is kept comfortably inside that range with room to spare.  It is
long enough to set up the scene and deliver the punchline, and
short enough to read like an actual text message rather than a
paragraph.  The validation code below enforces the same limits at
runtime, so the entry can never silently drift out of bounds if
the line is edited later.

Runtime behaviour
-----------------
Running this module writes the entry line, followed by a single
newline, to ``entry.txt`` inside the directory named by the
``OUTPUT_DIR`` environment variable, falling back to ``/output``
when the variable is not set.  The output directory is created if
it does not exist, and it is never cleared, because other files in
that directory are none of this program's business.  The written
file is given mode 0644 so it stays readable by whoever collects
the result.

Only the Python standard library is used.  There is no network
access, no randomness, and no dependency on the current time: the
same line comes out on every run, which is exactly what a judged
entry needs.
"""

import os
import stat
import sys

# The entry itself: the clock's text after the fifth snooze.
# Kept as a single constant so the joke is easy to find, count,
# and revise without hunting through the validation logic.
ENTRY_LINE = (
    "That's snooze five. I'm texting your 9 a.m. meeting: "
    "'He's in a committed relationship with the blanket now.'"
)

# Competition gate: the line must be between 1 and 139 characters.
MIN_LENGTH = 1
MAX_LENGTH = 139

# Name of the file the graders expect to find in the output dir.
OUTPUT_FILENAME = "entry.txt"

# Fallback output directory when OUTPUT_DIR is not provided.
DEFAULT_OUTPUT_DIR = "/output"

# Permission bits for the written file: readable by everyone,
# writable only by the owner.
OUTPUT_MODE = 0o644


def validate_line(line):
    """Check that ``line`` satisfies every rule of the brief.

    Raises ValueError with a human-readable message on the first
    problem found, and returns the line unchanged when it passes.
    Keeping validation separate from writing means the checks can
    be reasoned about (and tested) on their own.
    """
    if not isinstance(line, str):
        raise ValueError("entry line must be a string")

    if "\n" in line or "\r" in line:
        raise ValueError("entry line must be a single line")

    if line != line.strip():
        raise ValueError("entry line must not have surrounding space")

    if not line.strip():
        raise ValueError("entry line must not be empty or whitespace")

    length = len(line)
    if length < MIN_LENGTH:
        raise ValueError(
            "entry line is too short: %d chars, minimum is %d"
            % (length, MIN_LENGTH)
        )
    if length > MAX_LENGTH:
        raise ValueError(
            "entry line is too long: %d chars, maximum is %d"
            % (length, MAX_LENGTH)
        )

    return line


def output_directory():
    """Return the directory the entry file should be written to.

    The OUTPUT_DIR environment variable wins when it is set to a
    non-empty value; otherwise the conventional /output path is
    used.  The directory is created if needed, but its existing
    contents are never touched.
    """
    directory = os.environ.get("OUTPUT_DIR") or DEFAULT_OUTPUT_DIR
    os.makedirs(directory, exist_ok=True)
    return directory


def write_entry(line, directory):
    """Write ``line`` plus a trailing newline into ``directory``.

    Returns the full path of the written file.  The file is
    written as UTF-8 text and then chmodded to 0644 so the result
    is readable regardless of the process umask.
    """
    path = os.path.join(directory, OUTPUT_FILENAME)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(line)
        handle.write("\n")
    os.chmod(path, OUTPUT_MODE)
    return path


def describe(line, path):
    """Build a short human-readable summary of a successful run."""
    mode = stat.S_IMODE(os.stat(path).st_mode)
    return "wrote %d chars to %s (mode %04o): %s" % (
        len(line),
        path,
        mode,
        line,
    )


def main():
    """Validate the entry line and write it to the output dir.

    Failures are reported on stderr with a non-zero exit code
    instead of a traceback: an invalid line and an unwritable
    output directory are both operator errors, not crashes, and
    a clean message makes the cause obvious in grading logs.
    """
    try:
        line = validate_line(ENTRY_LINE)
    except ValueError as error:
        print("invalid entry line: %s" % error, file=sys.stderr)
        return 1

    try:
        directory = output_directory()
        path = write_entry(line, directory)
    except OSError as error:
        print("could not write entry: %s" % error, file=sys.stderr)
        return 1

    print(describe(line, path))
    return 0


if __name__ == "__main__":
    sys.exit(main())

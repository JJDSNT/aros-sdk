# AutoDocs: authoring and qualification

Owner direction, 2026-12-24. This is a shared engineering guideline for the
`JJDSNT/aros-*` projects, not a change to upstream AROS or its generators.

## Choose the documentation pipeline

Use the [AROS developer documentation](https://developers.aros.org/documentation/documenting.html)
and the conventions of the actual consumer. AutoDocs document public library
functions, class methods, tags, device commands and command-line interfaces;
private helpers need ordinary internal documentation, not a fabricated public
contract.

Do not confuse the AutoDoc source convention with a particular extractor.
The AROS master revision
[`8ccf1f68268d`](https://github.com/aros-development-team/AROS/commit/8ccf1f68268d68287c432f438a67c98fde200d74)
contains these distinct examples:

- [`workbench/locale/help/gendoc.py`](https://github.com/aros-development-team/AROS/blob/8ccf1f68268d68287c432f438a67c98fde200d74/workbench/locale/help/gendoc.py)
  generates AmigaGuide help files, not a general-purpose library API reference.
  Its [mmake recipe](https://github.com/aros-development-team/AROS/blob/8ccf1f68268d68287c432f438a67c98fde200d74/workbench/locale/help/mmakefile.src)
  scans commands, tools and utilities and then generates the help index.
- [`rom/graphics/polydraw.c`](https://github.com/aros-development-team/AROS/blob/8ccf1f68268d68287c432f438a67c98fde200d74/rom/graphics/polydraw.c)
  illustrates the library convention, including AROS_LH/AROS_LHA declarations
  interleaved with documentation.
- [`rom/graphics/documentation.c`](https://github.com/aros-development-team/AROS/blob/8ccf1f68268d68287c432f438a67c98fde200d74/rom/graphics/documentation.c)
  contains three separate AutoDocs for macros in one uncompiled C file. Another
  historical example is the [AmigaGuide DataType Makefile](https://github.com/aros-development-team/AROS/blob/8ccf1f68268d68287c432f438a67c98fde200d74/workbench/classes/datatypes/amigaguide/Makefile),
  whose autodoc target uses makedoc instead.

Thus one AutoDoc per C file is a requirement **when this gendoc.py is the
extractor**, not a universal restriction of the AutoDoc convention. Identify the
actual API documentation generator before reorganizing source files. A
documentation-only C file or a separate function file can be appropriate;
do not split or change runtime code solely on an unverified assumption.

## What the examined gendoc.py actually accepts

- Recursively visits files ending in `.c`, not headers or assembly.
- Matches an opening comment at the beginning of a line with at least six
  asterisks after the slash, a section heading NAME indented by four whitespace
  characters, and a closing line of at least seven asterisks and slash.
- Uses one regex search per file, not iteration: only the first matching block
  is processed. Earlier ordinary comments are not necessarily AutoDocs.
- Recognizes exact, uppercase headings with four whitespace characters of
  indentation. Use four spaces, with no trailing text or whitespace. The
  recognized headings at this revision are NAME, FORMAT, SYNOPSIS, LOCATION,
  FUNCTION, INPUTS, TAGS, RESULT, EXAMPLE, NOTES, BUGS, SEE ALSO, INTERNALS,
  HISTORY and TEMPLATE. INTERNALS and HISTORY are parsed but not emitted;
  empty public sections are omitted.
- INPUT and RETURN (singular or alternative spellings) are not headings.
  Their lines become body text of the previous recognized section. Likewise
  split comment markers around a library macro declaration are not equivalent
  to a plain SYNOPSIS heading for this parser.
- Reads and writes ISO-8859-15. Use text representable in that encoding for this
  pipeline (ASCII is the portable baseline); verify non-ASCII characters rather
  than assuming UTF-8.
- Uses the first token of the NAME body as the guide name. For this generator,
  use a unique bare name, without path separators or parentheses, and put
  qualification and signature in the appropriate source header/sections.
  Duplicate names can silently overwrite output in the same destination.

## Authoring conventions

A public entry needs a concise NAME and a correct FUNCTION, plus SYNOPSIS
(or FORMAT/TEMPLATE for a command), INPUTS and RESULT whenever applicable.
Document valid values, units, defaults, errors, ownership, allocation and
release, lifetimes, concurrency, reentrancy, context restrictions and
observable side effects. Add TAGS, EXAMPLE, NOTES, BUGS, SEE ALSO and LOCATION
as relevant. Cross-reference related public entries by their actual names.
Do not claim support or qualification beyond what the implementation provides.

For a plain standalone C AutoDoc consumed by gendoc.py, for example:

```c
/****** example.library/ExampleQuery ******************************

    NAME
        ExampleQuery - query the current state.

    SYNOPSIS
        BOOL ExampleQuery(const struct ExampleContext *context);

    FUNCTION
        Reports whether the context is ready.

    INPUTS
        context - a valid context owned by the caller.

    RESULT
        TRUE if ready, otherwise FALSE.

    SEE ALSO
        ExampleCreate()

******************************************************************/
```

Adapt the signature to the actual public ABI, including register declarations
where required. The example is illustrative, not a real AROS API.

## Qualification and definition of done

1. Pin the source revision, target and generator. Build the expected public
   inventory from the actual interface: library configuration/function list,
   public headers, class method list/aliases, tags and device or command
   contracts as applicable. Distinguish inherited interfaces, implementation
   helpers and optional profiles. A data type's public API is not the set of
   C symbols in its private implementation.
2. Check section syntax, encoding, names, signature and parameter consistency.
   If using gendoc.py, check for multiple extractable blocks in each C file and
   duplicate output names across the input tree. Document any intentional
   exceptions for a different tool.
3. Run the selected generator in a fresh, disposable output directory, using
   the appropriate project build target. For the exact help generator examined
   above, the invocation is:

   ```sh
   python3 <AROS-source>/workbench/locale/help/gendoc.py <source-dir> <output-dir>
   ```

   Do not write generated output into the reference SDK/image. Follow
   [WORKFLOW.md](WORKFLOW.md) for isolated builds and storage.
4. Compare the generated entries against the expected public inventory.
   Check missing, duplicate and unexpected entries; verify that section
   boundaries, synopsis, encoding and see-also links are readable in the
   actual destination format. An existing comment or successful exit code
   alone does not pass.
5. Keep a repeatable test (ideally in the project's documentation/CI gate)
   with positive and negative fixtures, including two distinct blocks in one
   file for gendoc.py. Record commands, revisions, results and gaps in the
   project's existing tracker. Do not modify the upstream generator or an
   upstream PR without separate authorization.

### Evidence for the current guideline

On 2026-12-24 the upstream Python script at the revision above was executed
in isolation, using a fixture with two valid named blocks in one C file:
only First.guide was generated; Second.guide was absent.
The TDTM_GETMARKED AutoDoc from the
[text.datatype change, PR 2900](https://github.com/aros-development-team/AROS/pull/2900)
(head `9ff55c5a95090b05cc568aced1a5a84a78013180`) was also processed from the
retrieved source text. Its INPUT and RETURN lines appeared in previous
sections, rather than separate Inputs and Result headings. This is a format
observation for this parser, not a change to the method or proof that all
other AutoDoc tools behave the same way.

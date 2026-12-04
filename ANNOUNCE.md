# Announcing novathesis v8.6.1

**nova**thesis v8.6.1 is out. It adds a new school, **Atlântica — Instituto Universitário**, and fixes a set of problems that showed up with author-year bibliography styles such as APA. There are no breaking changes: documents that build with v8.5.0 build with v8.6.1.

This release also carries v8.6.0, which was tagged but never announced.

## What's new

### Atlântica — Instituto Universitário

`\ntsetup{school=atlantica/cea}` gives the layout of the *Projeto Final de Licenciatura* of the BSc in Ciências da Engenharia Aeronáutica: A4, two-sided, Times New Roman 12 pt with 1.5 line spacing, the school's margins and running header and footer, the cover and the title page, the "sole responsibility" statement, and an optional dedication. It follows the school's *Normas* (February 2019) and the layout of a dozen real Atlântica theses, so where the two differ, the theses won.

Two things to know:

- The declaration on the conditions of reproduction is **off by default**, and its text is a generic placeholder. The official text is only on Atlântica's intranet; enable it with `print/copyright=true` and paste the real one into the school file.
- The student number is printed on the cover when you set `\SetAuthorStudentNumber*()={12345}` in `0-Config/3_cover.tex`. Other schools ignore it.

The template now supports 30 schools in 11 institutions.

### Times New Roman without Times New Roman

`style/font=times` used to fail on systems that do not have Times New Roman, Helvetica and Courier New, which means Overleaf and most Linux installations. Each missing font is now replaced by its metric-compatible TeX Gyre clone (Termes, Heros, Cursor), which ships with TeX Live.

## What was fixed in v8.6.1

- **Author-year styles (`style=apa`) no longer garble the references the template adds itself.** The AI-disclosure footnotes now cite in parentheses, the GAIDeT reference prints "Teixeira da Silva" correctly, and the reference to the template keeps "The Manual" and "LaTeX" capitalised.
- **The colophon** no longer runs the template reference into "This is a PDF/A-2b archival copy."
- **A school that awards a single degree** (`nova/fct/cbbi`, `nova/fct/di-adc`, `atlantica/cea`) no longer erases the author's choice of the variant of that degree.
- **Clearer errors:** `school=uminho` (a university, not a school) now says where its schools are, and an invalid degree names the school and lists the valid ones.

Full details are in the [changelog](https://github.com/joaomlourenco/novathesis/blob/main/CHANGELOG.md).

## Upgrading

- **Overleaf / zip download:** take the new version and keep your own files (`0-Config/`, `1-FrontMatter/`, `2-MainMatter/`, `3-BackMatter/`, `4-Bibliography/`, `5-Figures/`).
- **Git:** pull and rebuild.
- To check which version you have, run `make info`, or look for the `NT VERSION` line in the log. Please paste it in bug reports.

## Links

- Release and manual (PDF): <https://github.com/joaomlourenco/novathesis/releases/tag/v8.6.1>
- Wiki: <https://github.com/joaomlourenco/novathesis/wiki>
- Questions: <https://github.com/joaomlourenco/novathesis/discussions>
- Citing the template: the reference is added to your bibliography automatically (opt out with `\ntsetup{cite/template=false}`). If novathesis helped, a citation is the best thanks.

# SPDX-License-Identifier: BSD-2-Clause
""" Provides the summary and the annex of the findings of a document. """

# Copyright (C) 2020 EDISOFT
# Copyright (C) 2026 embedded brains GmbH & Co. KG
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions
# are met:
# 1. Redistributions of source code must retain the above copyright
#    notice, this list of conditions and the following disclaimer.
# 2. Redistributions in binary form must reproduce the above copyright
#    notice, this list of conditions and the following disclaimer in the
#    documentation and/or other materials provided with the distribution.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
# AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
# IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
# ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT OWNER OR CONTRIBUTORS BE
# LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
# CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
# SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
# INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
# CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
# ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
# POSSIBILITY OF SUCH DAMAGE.

import collections
from dataclasses import dataclass
import hashlib
import os
from typing import TYPE_CHECKING

from specitems import (Item, ItemGetValueContext, TextContent,
                       base64_to_hex_text, hash_file, list_terms)

from .directorystate import DirectoryState
from .inspection import (finding_identifier, finding_label, inspection_label,
                         is_superseded)
from .linkhub import LinkHub
from .pkgitems import BuildItem
from .sarif import (Finding, FindingKey, check_identifier, load, source_file)

if TYPE_CHECKING:  # pragma: no cover
    from .sphinxbuilder import SphinxBuilder

#: The link role of a document to an inspection group whose findings the
#: annex of the document lists.
FINDINGS_ROLE = "findings-inspection-group"

#: The link role of a document to an inspection group whose results the
#: document summarizes.
RESULTS_ROLE = "results-inspection-group"


def files(state: BuildItem, suffix: str) -> list[str]:
    """ Return the sorted files of the directory state with the suffix. """
    assert isinstance(state, DirectoryState)
    return sorted(path for path in state.files() if path.endswith(suffix))


@dataclass(frozen=True)
class _Disposed:
    """
    This class represents a finding of an analysis and the judged inspection
    which disposes it, if one exists.
    """

    finding: Finding
    inspection: Item | None
    path: str


def _sarif_label(path: str) -> str:
    digest = hashlib.sha256(path.encode("utf-8")).hexdigest()[:16]
    return f"FindingsSarif{digest}"


@dataclass(frozen=True)
class Group:
    """ This class represents an inspection group of the report. """

    item: Item
    findings: list[_Disposed]
    paths: list[str]

    @property
    def summary_label(self) -> str:
        """ Is the label of the section of the results of the group. """
        return f"FindingsSummary{self.item.ident}"

    @property
    def findings_label(self) -> str:
        """ Is the label of the annex section of the findings of the group. """
        return f"Findings{self.item.ident}"

    def open_findings(self) -> list[Finding]:
        """ Return the findings without a disposition. """
        return [
            disposed.finding for disposed in self.findings
            if disposed.inspection is None
        ]


def _listing_documents(group: Item) -> list[Item]:
    """ Return the enabled documents which list the findings of the group. """
    return [
        link.item for link in group.links_to_children(FINDINGS_ROLE)
        if link.item.enabled
    ]


def _inspections(group: Item) -> dict[tuple[str, str], Item]:
    """
    Return the current judged inspections of the group by the analysis and the
    identity of the inspected finding.
    """
    inspections: dict[tuple[str, str], Item] = {}
    for link in group.links_to_children("inspection-member"):
        inspection = link.item
        if is_superseded(inspection) or inspection["verdict"] is None:
            continue
        for inspected in inspection.links_to_parents("inspection-subject"):
            for scope in inspected["scopes"]:
                if scope["scope"] == "finding":
                    inspections[(inspected.item.uid,
                                 finding_identifier(scope))] = inspection
    return inspections


def _disposition(content: TextContent, disposed: _Disposed) -> str:
    inspection = disposed.inspection
    if inspection is None:
        return "**open**"
    verdict = content.escape(inspection["verdict"].replace("-", " "))
    reference = content.reference(inspection_label(inspection), inspection.uid)
    return f"{verdict} ({reference})"


def count(number: int, singular: str, plural: str) -> str:
    """ Return the number with the singular or the plural noun. """
    return f"{number} {singular if number == 1 else plural}"


def cell(content: TextContent, text: str) -> str:
    """ Return the escaped text for a table cell. """
    text = content.escape(text)
    # A lone hyphen in a table cell starts a bullet list.
    return "\\-" if text == "-" else text


def _breakable(content: TextContent, text: str) -> str:
    # A zero-width space lets LaTeX break a long location in a narrow column
    text = content.escape(text)
    for char in "/-_.":
        text = text.replace(char, f"{char}\u200b")
    return text


def _finding_order(pair: tuple[str, list[_Disposed]]) -> tuple[str, int, str]:
    finding = pair[1][0].finding
    return (finding.artifact.path, finding.line or 0, pair[0])


class FindingsProvider:
    """
    Provides the summary of the analysis results and the annex of the
    findings of a document.

    The summary presents the results of each inspection group which the
    document links with the results inspection group role.  The annex lists
    the findings of each inspection group which the document links with the
    findings inspection group role.  The links decide which document presents
    what, so a move from one document to another changes only links.
    """

    def __init__(self, builder: "SphinxBuilder") -> None:
        self._builder = builder
        builder.mapper.add_get_value(f"{builder.item.type}:/findings-summary",
                                     self._get_findings_summary)
        builder.mapper.add_get_value(f"{builder.item.type}:/findings-annex",
                                     self._get_findings_annex)

    def source_directories(self) -> list[str]:
        """ Return the source directories of the active context. """
        directories: list[str] = []
        for state in self._builder.inputs("rtems"):
            assert isinstance(state, DirectoryState)
            directories.append(state.directory)
        return directories

    def listed_groups(self) -> list[tuple[Item, str]]:
        """
        Return the inspection groups whose findings the annex lists, each with
        the name of its analysis, in the order of the links.
        """
        return [(link.item, link["analysis"])
                for link in self._builder.item.links_to_parents(FINDINGS_ROLE)]

    def results_groups(self) -> list[tuple[Item, str]]:
        """
        Return the inspection groups whose results the document summarizes,
        each with the name of its analysis, in the order of the links.
        """
        return [(link.item, link["analysis"])
                for link in self._builder.item.links_to_parents(RESULTS_ROLE)]

    def where(self, content: TextContent, group: "Group") -> str:
        """
        Return the subject of a sentence which names the place of the
        findings of the group.
        """
        documents = _listing_documents(group.item)
        if not documents or self._builder.item in documents:
            return f"Section {content.reference(group.findings_label)}"
        component = self._builder.component
        document = next(
            (document for document in documents
             if self._builder.director[document.uid].component is component),
            documents[0])
        cite = self._builder.mapper.substitute(f"${{{document.uid}:/cite}}")
        return f"The annex of the findings of {cite}"

    def group(self, group: Item) -> Group:
        """
        Return the findings of the analyses which the group covers, each with
        its disposition.

        A judged inspection of the group is the disposition of a finding.
        """
        inspections = _inspections(group)
        findings: list[_Disposed] = []
        all_paths: list[str] = []
        for link in group.links_to_parents("inspection-covered-analysis"):
            analysis = link.item
            paths = files(self._builder.director[analysis.uid], ".sarif")
            all_paths.extend(paths)
            for path in paths:
                for finding in load([path], self.source_directories()):
                    findings.append(
                        _Disposed(
                            finding,
                            inspections.get(
                                (analysis.uid, finding.identifier)), path))
        return Group(group, findings, all_paths)

    def _get_findings_summary(self, ctx: ItemGetValueContext) -> str:
        with self._builder.section_content(ctx) as (content, _):
            for item, _ in self.results_groups():
                group = self.group(item)
                with content.section(group.item["name"],
                                     label=group.summary_label):
                    content.add(group.item["text"])
                    total = len(group.findings)
                    disposed = total - len(group.open_findings())
                    content.wrap(f"""The covered analyses reported
{count(total, "finding", "findings")}.
{count(disposed, "finding has", "findings have")} a disposition.
{self.where(content, group)} lists each finding.""")
                    counts = collections.Counter(
                        disposed.finding.rule for disposed in group.findings)
                    opened = collections.Counter(
                        finding.rule for finding in group.open_findings())
                    if counts:
                        rows: list[tuple[str,
                                         ...]] = [("Rule", "Findings", "Open")]
                        # A grid table is reStructuredText in every format.
                        rows.extend((f"``{rule}``", str(counts[rule]),
                                     str(opened[rule]))
                                    for rule in sorted(counts))
                        content.add_grid_table(rows, [60, 20, 20])
            return content.join()

    def _location(self, content: TextContent, finding: Finding) -> str:
        """
        Return the location of the finding.  If the SDD documents the file of
        a file artifact, then a location with a line links to the line in the
        source listing of the SDD, otherwise the file links to the file in the
        SDD.  The file of a file artifact which the SDD does not document has
        the format of a path.
        """
        artifact = finding.artifact
        if artifact.display == "-":
            return cell(content, finding.location)
        if artifact.item or artifact.document or \
                not finding.location.startswith(artifact.display):
            return _breakable(content, finding.location)
        rest = content.escape(finding.location[len(artifact.display):])
        link_hub = self._builder.input("link-hub")
        assert isinstance(link_hub, LinkHub)
        try:
            if finding.line is not None and \
                    finding.location == f"{artifact.display}:{finding.line}":
                return link_hub.get_file_line_sdd_link(artifact.display,
                                                       finding.line,
                                                       self._builder.mapper)
            file = link_hub.get_file_sdd_link(artifact.display,
                                              self._builder.mapper)
        except KeyError:
            file = content.path(artifact.display)
        return f"{file}{rest}"

    def _code_excerpt(self, content: TextContent, finding: Finding) -> None:
        """
        Add the reported line of the finding and the two lines before and after
        it, if the finding has a line in a file of the source directories.
        """
        path = source_file(finding.artifact, self.source_directories())
        if path is None or finding.line is None:
            return
        with open(path, "r", encoding="utf-8", errors="replace") as src:
            lines = src.read().splitlines()
        if not 0 < finding.line <= len(lines):
            return
        first = max(1, finding.line - 2)
        code = lines[first - 1:finding.line + 2]
        language = "c" if os.path.splitext(path)[1] in (".c", ".h",
                                                        ".inc") else "none"
        with content.latex_font_size("footnotesize"):
            with content.directive("code-block",
                                   value=language,
                                   options=[
                                       ":linenos:", f":lineno-start: {first}",
                                       ":emphasize-lines: "
                                       f"{finding.line - first + 1}"
                                   ]):
                content.append(code)

    def _get_findings_annex(self, ctx: ItemGetValueContext) -> str:
        with self._builder.section_content(ctx) as (content, _):
            for item, analysis in self.listed_groups():
                group = self.group(item)
                with content.section(f"Findings of {analysis}",
                                     label=group.findings_label):
                    if not group.findings:
                        content.add(
                            "The covered analyses reported no finding.")
                    self._add_sarif_files(content, group)
                    reports: dict[str, list[_Disposed]] = {}
                    keys: dict[str, FindingKey] = {}
                    for disposed in group.findings:
                        check_identifier(keys, disposed.finding)
                        reports.setdefault(disposed.finding.identifier,
                                           []).append(disposed)
                    for identifier, disposed_list in sorted(
                            reports.items(), key=_finding_order):
                        self._add_finding(content, identifier, disposed_list)
            return content.join()

    def _relative_path(self, path: str) -> str:
        return os.path.relpath(
            path,
            self._builder.mapper.substitute(
                "${/pkg/component:/deployment-directory}"))

    def _add_sarif_files(self, content: TextContent, group: Group) -> None:
        """
        Add the SARIF files of the group which contain findings with their
        digests, and the count of the other SARIF files.
        """
        used = {disposed.path for disposed in group.findings}
        if used:
            content.add(
                "These SARIF files of the covered analyses contain the "
                "findings:")
            for path in sorted(used):
                relative = self._relative_path(path)
                digest = base64_to_hex_text(hash_file(path))
                content.add_label(_sarif_label(relative))
                content.add(
                    f"- {content.path(relative)} with an SHA512 digest "
                    f"of {digest}")
        others = [path for path in group.paths if path not in used]
        if others:
            directories = list_terms(
                sorted({
                    content.path(self._relative_path(os.path.dirname(path)))
                    for path in others
                }))
            content.wrap(f"""The covered analyses produced
{count(len(others), "further SARIF file", "further SARIF files")} without a
finding in {directories}.""")

    def _add_finding(self, content: TextContent, identifier: str,
                     disposed_list: list[_Disposed]) -> None:
        disposed = disposed_list[0]
        finding = disposed.finding
        artifact = finding.artifact
        title = f"{identifier}: {finding.rule}"
        if not (artifact.item or artifact.document or artifact.path == "-"):
            title = f"{title} in {os.path.basename(artifact.display)}"
        with content.section(title, label=finding_label(identifier)):
            content.add_definition_item("Location",
                                        self._location(content, finding))
            content.add_definition_item("Rule", content.code(finding.rule))
            content.add_definition_item("Message",
                                        content.escape(finding.message))
            content.add_definition_item(
                "Reports", count(len(disposed_list), "report", "reports"))
            content.add_definition_item(
                "SARIF files", ", ".join(
                    content.reference(_sarif_label(self._relative_path(path)),
                                      os.path.basename(path)) for path in
                    sorted({disposed.path
                            for disposed in disposed_list})))
            content.add_definition_item("Disposition",
                                        _disposition(content, disposed))
            self._code_excerpt(content, finding)

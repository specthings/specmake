# SPDX-License-Identifier: BSD-2-Clause
""" Tests for the spamrbuilder module. """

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

# REUSE-IgnoreStart

from pathlib import Path
import re

from pathlib import Path

import pytest
from specitems import MarkdownContent, SphinxContent

from specmake import SpamrBuilder
import specmake.spamrbuilder
from specmake.sarif import Artifact, Finding, Position
from specmake.findings import Group
from specmake.spamrbuilder import _METRICS, _load_code_metrics

from .util import build_document, get_document_text


def test_spamrbuilder(caplog, tmpdir, monkeypatch):
    package, text = build_document(
        caplog, tmpdir, "doc-paf-spamr",
        ["aggregate-test-results", "link-hub", "paf-spamr"])
    spamr_builder = package.director["/pkg/deployment/doc-paf-spamr"]
    assert isinstance(spamr_builder, SpamrBuilder)

    # The builder evaluates each metric of the quality model
    assert set(key for key, _ in _METRICS) == set(spamr_builder._thresholds)
    assert text.replace("\u200b",
                        "") == r""".. SPDX-License-Identifier: CC-BY-SA-4.0

.. Copyright (C) 2026 embedded brains GmbH & Co. KG

.. table::
    :class: longtable
    :widths: 34,36,15,15

    +-+-+-+-+
    | Metric | Value | Threshold | Result |
    +=+=+=+=+
    | Requirement implementation coverage | 3 of 23 requirements | 1 | **NOK** |
    +-+-+-+-+
    | Requirement completeness | 1 of 23 requirements | 0 | **NOK** |
    +-+-+-+-+
    | V&V coverage | 0 of 1 function | 1 | **NOK** |
    +-+-+-+-+
    | Requirement clarity | 0.08 | 0 | OK |
    +-+-+-+-+
    | Documentation suitability | Y or NA only | 1 | OK |
    +-+-+-+-+
    | Cyclomatic complexity (VG) | 1 of 5 functions | 10 | **NOK** |
    +-+-+-+-+
    | Nesting level | 1 of 5 functions | 5 | **NOK** |
    +-+-+-+-+
    | Lines of code (LOC) | 1 of 2 files | 500 | **NOK** |
    +-+-+-+-+
    | Comment frequency | 2 of 5 functions | 30 % | **NOK** |
    +-+-+-+-+
    | Requirement testability | 34.8 % (8 of 23 requirements) | 80 % | **NOK** |
    +-+-+-+-+
    | Static analysis disposition | 12.5 % (2 of 16 findings) | 100 % | **NOK** |
    +-+-+-+-+
    | SPR/NCR status | 3 open issues | n.a. | n.a. |
    +-+-+-+-+
    | Safety activities adequacy | Y or NA only | 1 | OK |
    +-+-+-+-+
    | User documentation clarity | 0.02 | 0 | **NOK** |
    +-+-+-+-+
    | User documentation completeness | 1 document file, 2 items | 0 | **NOK** |
    +-+-+-+-+
    | User manual suitability | Y or NA only | 1 | OK |
    +-+-+-+-+
    | Milestone tracking | \- | n.a. | n.a. |
    +-+-+-+-+
    | RID/action status | 1 open action | n.a. | n.a. |
    +-+-+-+-+

The package has 23 related requirements. 3 of them have an associated
validation.

The following requirements have no validation:

- /req/glossary

- /req/perf-runtime

- /req/perf-runtime-environment

- /req/perf-runtime-environment-dirty-cache

- /req/perf-runtime-environment-full-cache

- /req/perf-runtime-environment-hot-cache

- /req/perf-runtime-environment-load

- /req/root

- /rtems/req/action

- /rtems/req/action-2

- /rtems/req/define-not-defined

- /rtems/req/func

- /rtems/req/group

- /rtems/req/group-no-identifier

- /rtems/req/perf

- /rtems/req/perf-no-results

- /rtems/target-a

- /testsuites/unit

- /testsuites/validation

- /testsuites/validation-refinement

The analysis Quality scanner found an open finding in 1 of 23 related
requirements.

- /rtems/req/action

Section :ref:`FindingsPkgSpamrGroupQualityScanner` lists each finding with its
disposition.

The package has 1 pre-qualified API function. 0 of them have a requirement with
an associated validation.

The following pre-qualified API functions have no requirement with a validation:

- /rtems/if/func

The package has 23 related requirements. 8 of them are verified by test.

The table counts the open and the closed issues of this package version by
issue database. The package status gives the status of each issue. An issue
which does not apply to this package version is not counted.

.. table::
    :class: longtable
    :widths: 60,20,20

    +-+-+-+
    | Issue database | Open | Closed |
    +=+=+=+
    | Issue | 2 | 1 |
    +-+-+-+
    | RTEMS Ticket | 1 | 1 |
    +-+-+-+

The following RIDs are open:

- `Issue issue 44 <https://www.foo.org/bar?id=44>`_

The actions are the issues of this package version with the label MAI.

- Actions issued: 1

- Actions closed: 0

- Actions open: 1

The RIDs are the issues of this package version with the label RID.

- RIDs issued: 2

- RIDs closed: 1

- RIDs open: 1

The pre-qualified source code has 618 lines of code and preprocessor
directives.

.. table::
    :class: longtable
    :widths: 40,20,20,20

    +-+-+-+-+
    | Metric | Threshold | Exceeded | Total |
    +=+=+=+=+
    | Cyclomatic complexity (VG) | 10 | 1 | 5 functions |
    +-+-+-+-+
    | Nesting level | 5 | 1 | 5 functions |
    +-+-+-+-+
    | Lines of code (LOC) | 500 | 1 | 2 files |
    +-+-+-+-+
    | Comment frequency | 30 % | 2 | 5 functions |
    +-+-+-+-+

Section :ref:`AnnexCodeMetrics` lists each function and file which exceeds a
threshold. The file
:file:`build/src/spamr/metrixplusplus/metrixplusplus.csv` of the package
contains the values of all regions.

The analysis Quality scanner found an open finding in 1 document file and in 2
items. Section :ref:`FindingsPkgSpamrGroupQualityScanner` lists each finding
with its disposition.

The analysis scanned these documents:

- /pkg/source/doc-a

- /pkg/source/doc-b

.. _FindingsSummaryPkgSpamrGroupCppcheck:

Cppcheck
--------

The members inspect the findings of Cppcheck.

The covered analyses reported 7 findings. 1 finding has a disposition. Section
:ref:`FindingsPkgSpamrGroupCppcheck` lists each finding.

.. table::
    :class: longtable
    :widths: 60,20,20

    +-+-+-+
    | Rule | Findings | Open |
    +=+=+=+
    | ``checkersReport`` | 1 | 1 |
    +-+-+-+
    | ``missingIncludeSystem`` | 1 | 1 |
    +-+-+-+
    | ``syntaxError`` | 1 | 1 |
    +-+-+-+
    | ``unusedFunction`` | 2 | 2 |
    +-+-+-+
    | ``variableScope`` | 2 | 1 |
    +-+-+-+

.. _FindingsSummaryPkgSpamrGroupClangAnalyzer:

CLANG Static Analyzer
---------------------

The members inspect the findings of the CLANG Static Analyzer.

The covered analyses reported 2 findings. 0 findings have a disposition.
Section :ref:`FindingsPkgSpamrGroupClangAnalyzer` lists each finding.

.. table::
    :class: longtable
    :widths: 60,20,20

    +-+-+-+
    | Rule | Findings | Open |
    +=+=+=+
    | ``core.NullDereference`` | 1 | 1 |
    +-+-+-+
    | ``deadcode.DeadStores`` | 1 | 1 |
    +-+-+-+

.. _FindingsSummaryPkgSpamrGroupNopinion:

Errata checker
--------------

The members inspect the findings of the errata checker.

The covered analyses reported 3 findings. 1 finding has a disposition. Section
:ref:`FindingsPkgSpamrGroupNopinion` lists each finding.

.. table::
    :class: longtable
    :widths: 60,20,20

    +-+-+-+
    | Rule | Findings | Open |
    +=+=+=+
    | ``TN-0009/back-to-back-store`` | 2 | 1 |
    +-+-+-+
    | ``TN-0011/atomic-not-aligned`` | 1 | 1 |
    +-+-+-+

.. _FindingsSummaryPkgSpamrGroupQualityScanner:

Quality scanner
---------------

The members inspect the open TBD and TBC markers.

The covered analyses reported 4 findings. 0 findings have a disposition.
Section :ref:`FindingsPkgSpamrGroupQualityScanner` lists each finding.

.. table::
    :class: longtable
    :widths: 60,20,20

    +-+-+-+
    | Rule | Findings | Open |
    +=+=+=+
    | ``TBC`` | 2 | 2 |
    +-+-+-+
    | ``TBD`` | 2 | 2 |
    +-+-+-+

.. _FindingsPkgSpamrGroupCppcheck:

Findings of Cppcheck
--------------------

These SARIF files of the covered analyses contain the findings:

.. _FindingsSarifd608daa58a2a88d9:

- :file:`build/src/spamr/cppcheck/cppcheck.sarif` with an SHA512 digest of 5301b9bf50b585ca34636dab78a4301af0e6cb8c7168834a2ee5d4826b29f14d2e0c47b1d6cf83b438598dc1be1840951b045734c45a3634bd56b03e28112021

.. _FindingCPCGQY46Q:

CPC-GQY46Q: checkersReport
^^^^^^^^^^^^^^^^^^^^^^^^^^

Location
    \-

Rule
    ``checkersReport``

Message
    Active checkers: 160/592

Reports
    1 report

SARIF files
    :ref:`cppcheck.sarif <FindingsSarifd608daa58a2a88d9>`

Disposition
    **open**

.. _FindingCPCAW4UEL:

CPC-AW4UEL: syntaxError in c.c
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Location
    :file:`/elsewhere/c.c`:7

Rule
    ``syntaxError``

Message
    syntax error

Reports
    1 report

SARIF files
    :ref:`cppcheck.sarif <FindingsSarifd608daa58a2a88d9>`

Disposition
    **open**

.. _FindingCPCOVRINA:

CPC-OVRINA: variableScope in a.c
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Location
    :file:`cpukit/a.c`:3

Rule
    ``variableScope``

Message
    The scope of the variable 'x' can be reduced.

Reports
    1 report

SARIF files
    :ref:`cppcheck.sarif <FindingsSarifd608daa58a2a88d9>`

Disposition
    compliant (:ref:`/pkg/spamr/inspection-cppcheck
    <InspectionPkgSpamrInspectionCppcheck>`)

.. _FindingCPCBYHUSI:

CPC-BYHUSI: missingIncludeSystem in b.c
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Location
    :file:`cpukit/b.c`

Rule
    ``missingIncludeSystem``

Message
    Include file: <stdio.h> not found.

Reports
    1 report

SARIF files
    :ref:`cppcheck.sarif <FindingsSarifd608daa58a2a88d9>`

Disposition
    **open**

.. _FindingCPC7VCNIL:

CPC-7VCNIL: variableScope in b.c
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Location
    :file:`cpukit/b.c`:9

Rule
    ``variableScope``

Message
    The scope of the variable 'y' can be reduced.

Reports
    1 report

SARIF files
    :ref:`cppcheck.sarif <FindingsSarifd608daa58a2a88d9>`

Disposition
    **open**

.. _FindingCPCGZXWYB:

CPC-GZXWYB: unusedFunction in dev ice.c
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Location
    :file:`cpukit/dev ice.c`:2

Rule
    ``unusedFunction``

Message
    The function 'g' is never used.

Reports
    1 report

SARIF files
    :ref:`cppcheck.sarif <FindingsSarifd608daa58a2a88d9>`

Disposition
    **open**

.. _FindingCPCA3GPTL:

CPC-A3GPTL: unusedFunction in driver#1.c
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Location
    :file:`cpukit/driver#1.c`:1

Rule
    ``unusedFunction``

Message
    The function 'f' is never used.

Reports
    1 report

SARIF files
    :ref:`cppcheck.sarif <FindingsSarifd608daa58a2a88d9>`

Disposition
    **open**

.. _FindingsPkgSpamrGroupClangAnalyzer:

Findings of the Clang Static Analyzer
-------------------------------------

These SARIF files of the covered analyses contain the findings:

.. _FindingsSarifd006670b3a7e0c23:

- :file:`build/src/spamr/clang-analyzer/2026-10-13-100000-1-1/report-a.sarif` with an SHA512 digest of f7d3cbe5b6414a1a2e5e665e940ce223cf48dbb583afbe0340818a0832e3fb73d8526e5692a5231eaf55f2a2d80172477dd1b83bfcc3a4b26a4e857b2c2af0d7

The covered analyses produced 1 further SARIF file without a finding in
:file:`build/src/spamr/clang-analyzer/2026-10-13-100000-1-1`.

.. _FindingCSAETJGPL:

CSA-ETJGPL: deadcode.DeadStores in iovprintf.c
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Location
    :file:`cpukit/dev/iovprintf.c`:117

Rule
    ``deadcode.DeadStores``

Message
    Value stored to 'num' is never read

Reports
    1 report

SARIF files
    :ref:`report-a.sarif <FindingsSarifd006670b3a7e0c23>`

Disposition
    **open**

.. _FindingCSATXAZTL:

CSA-TXAZTL: core.NullDereference in heap.c
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Location
    :file:`cpukit/score/src/heap.c`:42

Rule
    ``core.NullDereference``

Message
    Dereference of null pointer

Reports
    1 report

SARIF files
    :ref:`report-a.sarif <FindingsSarifd006670b3a7e0c23>`

Disposition
    **open**

.. _FindingsPkgSpamrGroupNopinion:

Findings of the errata checker
------------------------------

These SARIF files of the covered analyses contain the findings:

.. _FindingsSarif3fd0a09846236369:

- :file:`build/src/spamr/nopinion/nopinion.sarif` with an SHA512 digest of a4f1fd9c764af9c3d407c2f972dbe69e32416e1d2e85bf2e07780bde49881d358678cd307157813509a95402fbfa8a3552fdb801a91be3aa355e781d95357649

.. _FindingNOPJTB64K:

NOP-JTB64K: TN-0009/back-to-back-store in app.exe
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Location
    :file:`LIBDIR/app.exe` g

Rule
    ``TN-0009/back-to-back-store``

Message
    TN-0009 back-to-back-store

Reports
    1 report

SARIF files
    :ref:`nopinion.sarif <FindingsSarif3fd0a09846236369>`

Disposition
    **open**

.. _FindingNOP5U2JQX:

NOP-5U2JQX: TN-0009/back-to-back-store in librtemscpu.a(m.o)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Location
    :file:`LIBDIR/librtemscpu.a(m.o)` f

Rule
    ``TN-0009/back-to-back-store``

Message
    TN-0009 back-to-back-store

Reports
    1 report

SARIF files
    :ref:`nopinion.sarif <FindingsSarif3fd0a09846236369>`

Disposition
    not applicable (:ref:`/pkg/spamr/inspection-nopinion
    <InspectionPkgSpamrInspectionNopinion>`)

.. _FindingNOPTLSLEN:

NOP-TLSLEN: TN-0011/atomic-not-aligned in librtemscpu.a(n.o)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Location
    :file:`LIBDIR/librtemscpu.a(n.o)`

Rule
    ``TN-0011/atomic-not-aligned``

Message
    TN-0011 atomic-not-aligned possible

Reports
    1 report

SARIF files
    :ref:`nopinion.sarif <FindingsSarif3fd0a09846236369>`

Disposition
    **open**

.. _FindingsPkgSpamrGroupQualityScanner:

Findings of the quality scanner
-------------------------------

These SARIF files of the covered analyses contain the findings:

.. _FindingsSarif6dd20c2a6c490026:

- :file:`build/src/spamr/quality-scanner/tbd-tbc-in-documentation-sources.sarif` with an SHA512 digest of f38617c7980fcff327b1453c8ee3187248b161be2fd5426c8e79af7e944130e8719d8483ca2269793c94efb29e19af93e556b99c7dd364f113436293f705ca94

.. _FindingQSC52256U:

QSC-52256U: TBC
^^^^^^^^^^^^^^^

Location
    /pkg/component:/name

Rule
    ``TBC``

Message
    TBC found

Reports
    1 report

SARIF files
    :ref:`tbd-tbc-in-documentation-sources.sarif
    <FindingsSarif6dd20c2a6c490026>`

Disposition
    **open**

.. _FindingQSCO5IZWM:

QSC-O5IZWM: TBD
^^^^^^^^^^^^^^^

Location
    /pkg/source/doc-a: source/a.rst:5

Rule
    ``TBD``

Message
    TBD found

Reports
    1 report

SARIF files
    :ref:`tbd-tbc-in-documentation-sources.sarif
    <FindingsSarif6dd20c2a6c490026>`

Disposition
    **open**

.. _FindingQSC3B57TE:

QSC-3B57TE: TBC
^^^^^^^^^^^^^^^

Location
    /pkg/source/doc-a: source/a.rst:9

Rule
    ``TBC``

Message
    TBC found

Reports
    1 report

SARIF files
    :ref:`tbd-tbc-in-documentation-sources.sarif
    <FindingsSarif6dd20c2a6c490026>`

Disposition
    **open**

.. _FindingQSCN6LNMA:

QSC-N6LNMA: TBD
^^^^^^^^^^^^^^^

Location
    /rtems/req/action:/text

Rule
    ``TBD``

Message
    TBD found

Reports
    1 report

SARIF files
    :ref:`tbd-tbc-in-documentation-sources.sarif
    <FindingsSarif6dd20c2a6c490026>`

Disposition
    **open**

:file:`cpukit/a.c`

.. table::
    :class: longtable
    :widths: 44,14,14,14,14

    +-+-+-+-+-+
    | Function | Line | VG | Nesting | Comments |
    +=+=+=+=+=+
    | complex | 563 | **12** | 2 | 0 % |
    +-+-+-+-+-+
    | deep | 580 | 6 | **7** | **41 %** |
    +-+-+-+-+-+

:file:`cpukit/b.c`

.. table::
    :class: longtable
    :widths: 44,14,14,14,14

    +-+-+-+-+-+
    | Function | Line | VG | Nesting | Comments |
    +=+=+=+=+=+
    | chatty | 12 | 0 | 1 | **33 %** |
    +-+-+-+-+-+

.. table::
    :class: longtable
    :widths: 80,20

    +-+-+
    | File | Lines of code |
    +=+=+
    | :file:`cpukit/a.c` | 605 |
    +-+-+"""

    # Check that LaTeX can break the locations of the annex tables
    assert ":file:`cpukit/\u200ba.\u200bc`:3" in text
    assert "/\u200bpkg/\u200bsource/\u200bdoc-\u200ba: source/\u200ba.\u200brst:5" in text

    # Check that a run discards the cached values of a previous run
    spamr_builder.__dict__["_issues"] = []
    spamr_builder.run()
    assert "No RID is open." not in spamr_builder.mapper.substitute(
        "${.:/sprs-and-ncrws}")

    # Check that a changed package status or issue rebuilds the document
    director = package.director
    changes = director["/pkg/spamr/package-changes"]
    digest = changes.digest()
    description = "${/pkg/component:/cite-group:spamr}"
    changes.item["change-list"][0]["description"] = description
    assert changes.digest() != digest
    digest = changes.digest()
    issue = director.item_cache["/pkg/issue/spamr-rid"]
    issue.data["subject"] = "Other subject"
    assert changes.digest() != digest
    digest = changes.digest()
    database = issue.parent("issue-member")
    database.data["url"] = "https://www.foo.org/other?id=${.:/identifier}"
    assert changes.digest() != digest
    digest = changes.digest()
    status = director.item_cache["/pkg/spamr/package-status"]
    for link in status.data["links"]:
        if link["uid"] == "../issue/spamr-rid":
            link["status"] = "closed"
    assert changes.digest() != digest
    director.build_package(only=["/pkg/deployment/doc-paf-spamr"])
    index_rst = Path(director["/pkg/build/doc-paf-spamr"].directory
                     ) / "source" / "index.rst"
    text = get_document_text(tmpdir, index_rst)
    assert "No RID is open." in text
    assert "- RIDs open: 0" in text

    # Check that the file of a location links to the SDD
    finding = Finding("cppcheck", "variableScope",
                      Artifact("a.c", "a.c", None, None), None, "m",
                      Position("a.c:3"))
    content = spamr_builder.mapper.create_content()
    location = spamr_builder.findings._location(content, finding)
    assert location.replace(str(tmpdir), "") == \
        "`a.c </pkg/doc-ddf-sdd/html/a_8c.html>`__:3"
    finding = Finding("cppcheck", "variableScope",
                      Artifact("a.c", "a.c", None, None), None, "m",
                      Position("a.c:3", 3))
    location = spamr_builder.findings._location(content, finding)
    assert location.replace(str(tmpdir), "") == \
        "`a.c:3 </pkg/doc-ddf-sdd/html/a_8c_source.html#l00003>`__"

    # Check the content without findings and thresholds
    group_item = director.item_cache["/pkg/spamr/group-cppcheck"]
    monkeypatch.setattr(spamr_builder.findings, "group",
                        lambda group: Group(group, [], []))
    monkeypatch.setattr(spamr_builder.findings, "listed_groups",
                        lambda: [(group_item, "Cppcheck")])
    monkeypatch.setattr(spamr_builder.findings, "results_groups",
                        lambda: [(group_item, "Cppcheck")])
    spamr_builder.__dict__["_groups"] = [Group(group_item, [], [])]
    thresholds = dict((key, None) for key in spamr_builder._thresholds)
    spamr_builder.__dict__["_thresholds"] = thresholds
    mapper = spamr_builder.mapper
    for name, text in (
        ("annex-functions", "No function exceeds a threshold."),
        ("annex-files", "No file exceeds the threshold."),
    ):
        assert mapper.substitute(f"${{.:/{name}}}") == text
    assert mapper.substitute("${.:/findings-annex:1}") == """\
.. _FindingsPkgSpamrGroupCppcheck:

Findings of Cppcheck
--------------------

The covered analyses reported no finding."""
    assert mapper.substitute("${.:/findings-summary:1}") == """\
.. _FindingsSummaryPkgSpamrGroupCppcheck:

Cppcheck
--------

The members inspect the findings of Cppcheck.

The covered analyses reported 0 findings. 0 findings have a disposition.
Section :ref:`FindingsPkgSpamrGroupCppcheck` lists each finding."""
    spamr_builder.__dict__["_issues"] = []
    assert mapper.substitute("${.:/sprs-and-ncrws}") == "No RID is open."
    spamr_builder.__dict__["_requirements"] = []
    assert mapper.substitute(
        "${.:/requirement-implementation-and-vv-coverage}"
    ) == """The package has 0 related requirements. 0 of them have an associated
validation."""
    assert mapper.substitute("${.:/requirements-completeness}") == \
        "The analysis Quality scanner found an open finding in 0 of 0 " \
        "related\nrequirements.\n\nSection " \
        ":ref:`FindingsPkgSpamrGroupQualityScanner` lists each finding " \
        "with its\ndisposition."
    requirement = spamr_builder.input("spec").item_cache["/rtems/req/func"]
    requirement.view["validated"] = True
    spamr_builder.__dict__["_requirements"] = [requirement]
    del spamr_builder.__dict__["_functions_without_validation"]
    assert mapper.substitute("${.:/vv-coverage-unit-integration-level}") == \
        "The package has 1 pre-qualified API function. 1 of them have a " \
        "requirement with\nan associated validation."
    function = spamr_builder.input("spec").item_cache["/rtems/if/func"]
    function.view["pre-qualified"] = False
    del spamr_builder.__dict__["_api_functions"]
    del spamr_builder.__dict__["_functions_without_validation"]
    assert mapper.substitute("${.:/vv-coverage-unit-integration-level}") == \
        "The package has 0 pre-qualified API functions. 0 of them have a " \
        "requirement\nwith an associated validation."
    assert "suppressed" not in mapper.substitute(
        "${.:/user-documentation-completeness}")
    assert "scanned these documents" not in mapper.substitute(
        "${.:/user-documentation-completeness}")
    overview = mapper.substitute("${.:/metrics-overview}")
    assert overview.count("n.a.") == 36
    assert re.search(
        r"\| Static analysis disposition +\| 100\.0 % \(0 of 0 "
        r"findings\) +\|", overview)

    # The code excerpt shows the reported line and two lines around it
    sources = Path(tmpdir) / "excerpt"
    sources.mkdir()
    (sources / "a.c").write_text("    int a;\nint b;\nint c;\nint d;\n",
                                 encoding="utf-8")
    (sources / "a.S").write_text("nop\n", encoding="utf-8")
    monkeypatch.setattr(spamr_builder.findings, "source_directories",
                        lambda: [str(sources)])

    def _excerpt(path: str, line: int | None) -> str:
        content = spamr_builder.mapper.create_content()
        assert isinstance(content, SphinxContent)
        finding = Finding("clang", "r", Artifact(path, path, None, None), None,
                          "m", Position(path, line))
        spamr_builder.findings._code_excerpt(content, finding)
        return "\n".join(content).replace("\u200b", "")

    assert _excerpt("a.c", 2) == """.. raw:: latex

    \\begin{footnotesize}

.. code-block:: c
    :linenos:
    :lineno-start: 1
    :emphasize-lines: 2

        int a;
    int b;
    int c;
    int d;

.. raw:: latex

    \\end{footnotesize}"""
    content = MarkdownContent(context="CC-BY-SA-4.0")
    spamr_builder.findings._code_excerpt(
        content,
        Finding("clang", "r", Artifact("a.c", "a.c", None, None), None, "m",
                Position("a.c", 2)))
    assert content.join() == """```{raw} latex
\\begin{footnotesize}
```

```{code-block} c
:linenos:
:lineno-start: 1
:emphasize-lines: 2
    int a;
int b;
int c;
int d;
```

```{raw} latex
\\end{footnotesize}
```"""
    assert ":emphasize-lines: 1" in _excerpt("a.S", 1)
    assert "code-block:: none" in _excerpt("a.S", 1)
    assert _excerpt("a.c", 9) == ""
    assert _excerpt("a.c", None) == ""
    assert _excerpt("b.c", 1) == ""

    # Check that a metric needs a metric source
    with pytest.raises(ValueError,
                       match="^/defs/quality-model: the metric "
                       "'milestone-tracking' has no metric source$"):
        spamr_builder._metric_source("milestone-tracking")

    # Check that a metric with a threshold needs a verdict
    thresholds["requirement-clarity"] = 0
    del spamr_builder.item.data["metric-verdicts"]["requirement-clarity"]
    with pytest.raises(ValueError):
        mapper.substitute("${.:/metrics-overview}")


def test_spamrbuilder_code_metrics_without_file_lines(tmpdir):
    path = Path(tmpdir) / "metrixplusplus.csv"
    path.write_text(
        "file,region,type,modified,line start,line end,"
        "std.code.complexity:cyclomatic,std.code.complexity:maxindent,"
        "std.code.lines:code,std.code.lines:comments,"
        "std.code.lines:preprocessor\n",
        encoding="utf-8")
    with pytest.raises(ValueError, match="--std.code.filelines.code"):
        _load_code_metrics(str(path), [])


# REUSE-IgnoreEnd

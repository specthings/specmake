# SPDX-License-Identifier: BSD-2-Clause
""" Directory state with run actions support. """

# Copyright (C) 2025, 2026 embedded brains GmbH & Co. KG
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

import os
from typing import Optional

from specitems import Item
from specware import run_command

from .dirstatebase import DirectoryStateBase
from .pkgitems import BuildItemMapper, PackageBuildDirector
from .runactions import RunActionsProvider


class DirectoryState(DirectoryStateBase):
    """ Produces a directory state by running actions. """

    def __init__(self,
                 director: PackageBuildDirector,
                 item: Item,
                 mapper: Optional[BuildItemMapper] = None) -> None:
        super().__init__(director, item, mapper)
        self.run_actions_provider = RunActionsProvider(self)

    def run_actions(self) -> None:
        """ Run the optional actions. """
        self.run_actions_provider.run(self.item.get("actions", {}))

    def run_post_actions(self) -> None:
        """ Run the optional post-actions. """
        self.run_actions_provider.run(self.item.get("post-actions", {}))

    def run(self) -> None:
        super().run()
        self.run_actions()


class RepositoryState(DirectoryState):
    """ Maintains a repository state. """

    def __init__(self, director: PackageBuildDirector, item: Item):
        super().__init__(director, item)
        director.add_submodule(self.directory)

    def lazy_verify(self) -> bool:
        stdout: list[str] = []
        status = run_command(["git", "rev-parse", "HEAD"], self.directory,
                             stdout)
        return status == 0 and self["commit"] == stdout[0].strip()

    def discard(self) -> None:
        super().discard()
        directory = self.git_directory
        if directory is None:
            return
        status = run_command([
            "git", "rm", "--cached", "--ignore-unmatch", "--quiet", "--",
            os.path.relpath(self.directory, directory)
        ], directory)
        assert status == 0


def reference_directory(director: PackageBuildDirector,
                        reference: Item) -> str | None:
    """
    Return the directory of the directory state which provides the files of
    the reference, or None if no directory state provides them.

    A directory state provides the files of a reference through a link with
    the reference directory role.

    Raises:
        ValueError: More than one directory state provides the files of the
            reference.
    """
    states = [
        director[item.uid]
        for item in reference.children("reference-directory")
    ]
    if not states:
        return None
    if len(states) > 1:
        uids = ", ".join(state.uid for state in states)
        raise ValueError(f"{reference.uid}: the directory states {uids} "
                         "provide the files of the reference")
    state = states[0]
    if not isinstance(state, DirectoryState):
        raise ValueError(f"{reference.uid}: {state.uid} provides the files of "
                         "the reference but is no directory state")
    return state.directory


def subject_directory(director: PackageBuildDirector,
                      target: Item) -> str | None:
    """
    Return the directory of the target of an inspection subject link, or None
    if the target has no directory.

    The directory of a reference is the directory of the directory state which
    provides its files.  The directory of a directory state is its own.
    """
    if target["type"] == "reference":
        return reference_directory(director, target)
    build_item = director[target.uid]
    if isinstance(build_item, DirectoryState):
        return build_item.directory
    return None

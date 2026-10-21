-- Ordinatics
-- Exact ordinal arithmetic and the transfinite declarations it licenses.
--
-- The Lean library carries the *declarations*: the ordinal limit, the ordinal
-- successor, ordinal application, and the position a deriver occupies. They are
-- stated over an abstract forming substrate, so any theory that supplies a
-- ground, a forming operation and the four relations can instantiate them
-- without restating them.
--
-- The Python package in this repository carries the *computations*: exact
-- ordinal arithmetic below omega^omega, ordinal calculus, and bounded typed
-- satisfaction. See src/ordinatics/ordinals.py.
--
-- Source: https://github.com/TimeLordRaps/ordinatics

import Ordinatics.Transfinite
import Ordinatics.Satisfiable
import Ordinatics.Independence
import Ordinatics.WeakPosition

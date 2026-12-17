from typing import Any, Iterable, Tuple
import copy
import warnings

import numpy as _np
import matplotlib.pyplot as _plt
from skimage import measure

from .elements import Graph, Single
from .texts import Text
from .arrows import Arrow
from .config import TikzConfig
from .colorbar import Colorbar
from .state import _next_imshow_num, main_name
from .latex_special import tex_text
from .colors import _tex_color
from .pie import Pie

class BaseAxes:
    def __init__(self):
        self._elements: dict[int, list] = {0: []}
        self._axis_options = {}
        self._axis_args = set()
        self._legend_on = False
        self._overlay_legend = False
        self._overlay_legend_entries = []
        self._overlay_special: dict[int, dict[str, Any]] = {}
        self._yticks = True
        self._fig = None
        if TikzConfig.USE_DECIMAL_COMMA:
            self._axis_args.add(f"/pgf/number format/.cd, use comma, 1000 sep={{{TikzConfig.THOUSANDS_SEP}}}")
        else:
            self._axis_args.add(f"/pgf/number format/.cd, 1000 sep={{{TikzConfig.THOUSANDS_SEP}}}")

        self._add_legend = []
        self._legend_lab_col: Any = None
        self._coordinates = {}
        self._cmap_bar: dict[int, None|Colorbar] = {0: None}

        self._ext_ymin = False
        self._ext_ymax = False

        self._int_ymin = None
        self._int_ymax = None

        self._preferred_lims = {}
        self._bar_labels = {}

        self._virtual = False
        self._extend = None

        self._later_reverse_x = False
        self._later_reverse_y = False

        self._externs = False

    def _get_overlay(self):
        return sorted(self._elements.keys())[-1]
    def _get_all_elements(self):
        return [i for l in self._elements.values() for i in l]
    def _get_free_overlay(self, cb=None):
        if len(self._elements[self._get_overlay()]) > 0 or (cb is not None and self._cmap_bar.get(self._get_overlay(), None) is not None and self._cmap_bar[self._get_overlay()] != cb):
            new_overlay = self._get_overlay() + 1
            self._elements[new_overlay] = []
            return new_overlay
        return self._get_overlay()
    def _add_overlay_legend_entry(self, entry):
        self._overlay_legend_entries.append(entry)
    def _get_element_overlay(self, element):
        for overlay, elements in self._elements.items():
            if element in elements:
                return overlay
        return None
    def _update_levels(self, which, new_level):
        if which not in self._preferred_lims:
            self._preferred_lims[which] = new_level
        else:
            if which in ["xmin", "ymin"]:
                self._preferred_lims[which] = min(self._preferred_lims[which], new_level)
            elif which in ["xmax", "ymax"]:
                self._preferred_lims[which] = max(self._preferred_lims[which], new_level)
    def _check_approximate_equal(self, a, b, tol=1e-5):
        return _np.count_nonzero(_np.abs(_np.asarray(a) - _np.asarray(b))/_np.max(_np.abs(b)) > tol) == 0

    def _update_axis_options(self, key, value):
        accepted = {"label style": (dict, " "), "tick style": (dict, " "), "tick label style": (dict, " "), "tick align": (str, "")}
        if isinstance(value, dict):
            value = value.copy()
        if key.startswith(("x", "y")):
            k = key.removeprefix("x").removeprefix("y").strip()
            set_ax = ("x" if key.startswith("x") else "y") + accepted[k][1]
            other_ax = ("y" if set_ax.strip() == "x" else "x") + accepted[k][1]
            if k not in accepted:
                self._axis_options[key] = value
            elif k in self._axis_options:
                if accepted[k][0] != type(value):
                    raise ValueError(f"Value for {key} must be of type {accepted[k][0].__name__}.")
                if accepted[k][0] == dict:
                    common_props = self._axis_options[k].copy()
                    setting_axis = {}
                    other_axis = {}
                    for vk in list(value.keys()).copy():
                        if vk in common_props:
                            if common_props[vk] == value[vk]:
                                value.pop(vk)
                            else:
                                other_axis[vk] = common_props.pop(vk)
                                self._axis_options[k].pop(vk)
                                setting_axis[vk] = value[vk]
                        else:
                            setting_axis[vk] = value[vk]
                    if other_axis:
                        if f"{other_ax}{k}" not in self._axis_options:
                            self._axis_options[f"{other_ax}{k}"] = {}
                        self._axis_options[f"{other_ax}{k}"].update(other_axis)
                    if setting_axis:
                        if f"{set_ax}{k}" not in self._axis_options:
                            self._axis_options[f"{set_ax}{k}"] = {}
                        self._axis_options[f"{set_ax}{k}"].update(setting_axis)
                    if common_props:
                        self._axis_options[k].update(common_props)
                elif accepted[k][0] == str:
                    if self._axis_options[k] != value:
                        self._axis_options[f"{set_ax}{k}"] = value
                        self._axis_options[f"{other_ax}{k}"] = self._axis_options.pop(k)                        
            else:
                if key not in self._axis_options and accepted[k][0] == dict:
                    self._axis_options[key] = {}
                if accepted[k][0] == dict:
                    self._axis_options[key].update(value)
                else:
                    self._axis_options[key] = value
        else:
            if key not in accepted:
                self._axis_options[key] = value
            elif accepted[key][0] != type(value):
                raise ValueError(f"Value for {key} must be of type {accepted[key][0].__name__}.")
            else:
                if "x" + accepted[key][1] + key in self._axis_options:
                    if accepted[key][0] == dict:
                        for vk in list(value.keys()).copy():
                            if vk in self._axis_options["x" + accepted[key][1] + key]:
                                self._axis_options["x" + accepted[key][1] + key].pop(vk)
                    elif accepted[key][0] == str:
                        self._axis_options.pop("x" + accepted[key][1] + key)
                if "y" + accepted[key][1] + key in self._axis_options:
                    if accepted[key][0] == dict:
                        for vk in list(value.keys()).copy():
                            if vk in self._axis_options["y" + accepted[key][1] + key]:
                                self._axis_options["y" + accepted[key][1] + key].pop(vk)
                    elif accepted[key][0] == str:
                        self._axis_options.pop("y" + accepted[key][1] + key)
                if key not in self._axis_options and accepted[key][0] == dict:
                    self._axis_options[key] = {}
                if accepted[key][0] == dict:
                    self._axis_options[key].update(value)
                self._axis_options[key] = value

    def _parse_entry(self, k, v):
        if v is None:
            return f"{k}"
        if isinstance(v, dict):
            return f"{k}={{" + ",\n".join(f"{kk}={vv}" for kk, vv in v.items() if vv != {}) + "}"
        return f"{k}={v}"

    def _plot(self, x, y, settings={}, xerr=None, yerr=None, overlay=None, note=None, cb=None, **style):
        if settings is None:
            settings = {}
        spec = None
        if self._get_overlay() in self._overlay_special:
            spec = ",\n".join([self._parse_entry(k, v) for k, v in self._overlay_special[self._get_overlay()].items()])
        if note != spec:
            self._get_free_overlay()
        if cb is not None:
            if self._cmap_bar.get(self._get_overlay(), None) is not None and self._cmap_bar[self._get_overlay()] != cb:
                self._get_free_overlay(cb=cb)
        if isinstance(self, Axes) and self._projection == "polar":
            x = _np.rad2deg(x)
        e = Graph(self, (x, y), settings, xerr=xerr, yerr=yerr, **style)
        if overlay is None:
            overlay = self._get_overlay()
        if cb is not None:
            self._cmap_bar[overlay] = cb
        if TikzConfig.USE_GROUPPLOTS and ("axvspan" in settings or "axhspan" in settings):
            self._elements[overlay].insert(0, e)
        else:
            self._elements[overlay].append(e)
        return e

    def _check_kwargs(self, func, allowed, **kwargs):
        blacklist = set(kwargs) - allowed
        for b in blacklist:
            warnings.warn(f"Ignoring unknown kwarg for {func}: {b}", Warning)
        return {k: v for k, v in kwargs.items() if k in allowed}

    def plot(self, *args, **kwargs):
        kws = {"fmt", "alpha", "color", "c", "linestyle", "ls", "linewidth", "lw", "marker", "markersize", "ms", "label"}
        kwargs = self._check_kwargs("plot", kws, **kwargs)
        if len(args) == 1:
            y = args[0]
            return self._plot(range(len(y)), y, **kwargs)
        elif len(args) == 2:
            x, y = args
            return self._plot(x, y, **kwargs)
        else:
            x,y,fmt = args[:3]
            return self._plot(x,y,fmt=fmt, **kwargs)

    def scatter(self, x, y, *args, **kwargs):
        kws = {"fmt", "alpha", "color", "c", "marker", "markersize", "s", "label", "cmap", "vmin", "vmax"}
        kwargs = self._check_kwargs("scatter", kws, **kwargs)

        if "s" in kwargs:
            s = kwargs.pop("s")
            if not isinstance(s, (int, float)):
                s = [i/50 for i in s]
            else:
                s /= 50
            kwargs["ms"] = s

        try:
            c = kwargs.get("c", kwargs.get("color", None))
            if c is None: raise ValueError("No color specified")
            if len(c) == len(x):
                if isinstance(c[0], (int, float)):
                    if "cmap" not in kwargs:
                        kwargs["cmap"] = Colorbar(cmap="viridis", lower=min(c), upper=max(c))
                    else:
                        cmap = kwargs["cmap"]
                        if isinstance(cmap, str):
                            vmin = kwargs.pop("vmin", min(c))
                            vmax = kwargs.pop("vmax", max(c))
                            kwargs["cmap"] = Colorbar(cmap=cmap, lower=vmin, upper=vmax)
        except: pass
        
        return self._plot(x, y, **kwargs, ls="", settings={"scatter": None}, cb = kwargs.get("cmap", None))

    def quiver(self, *args, **kwargs):
        kws = {"pivot", "scale", "color", "c", "alpha", "cmap", "width", "linewidth", "lw", "vmin", "vmax"}
        kwargs = self._check_kwargs("quiver", kws, **kwargs)
        X = Y = C = None
        if len(args) == 2:
            U, V = _np.atleast_1d(*args)
        elif len(args) == 3:
            U, V, C = _np.atleast_1d(*args)
        elif len(args) == 4:
            X, Y, U, V = _np.atleast_1d(*args)
        elif len(args) == 5:
            X, Y, U, V, C = _np.atleast_1d(*args)
        else:
            raise Warning("Invalid number of arguments for quiver. Expected 2 to 5 arguments.")
        nr, nc = (1, U.shape[0]) if U.ndim == 1 else U.shape
        if X is not None and Y is not None:
            X, Y = X.ravel(), Y.ravel()
            if len(X) == nc and len(Y) == nr:
                X, Y = (a.ravel() for a in _np.meshgrid(X, Y))
            elif len(X) != len(Y):
                raise Warning("X and Y must have the same length.")
        else:
            ind_grid = _np.meshgrid(_np.arange(nc), _np.arange(nr))
            X, Y = (a.ravel() for a in ind_grid)
        X, Y, U, V = (a.flatten() for a in (X, Y, U, V))
        sc = kwargs.pop("scale", None)
        if sc is not None:
            U *= sc
            V *= sc
        pivot = kwargs.get("pivot", None)
        if pivot is not None:
            if pivot == "tail":
                pass
            elif pivot == "middle":
                X -= U / 2
                Y -= V / 2
            elif pivot == "tip":
                X -= U
                Y -= V
            else:
                raise Warning(f"Invalid pivot: {pivot}. Must be one of 'tail', 'middle', or 'tip'.")
        if C is not None:
            cmap = kwargs.get("cmap", "viridis")
            kwargs["cmap"] = Colorbar(cmap=cmap, lower=kwargs.get("vmin", _np.min(C)), upper=kwargs.get("vmax", _np.max(C)))
            kwargs["C"] = C.flatten()
        else:
            kwargs["color"] = kwargs.get("color", kwargs.get("c", "k"))
            kwargs.pop("cmap", None)
        kwargs["u"] = U
        kwargs["v"] = V
        if "width" in kwargs:
            kwargs["line width"] = kwargs.pop("width")
        settings = {}
        settings["quiver"] = dict(u=r"\thisrow{u}", v=r"\thisrow{v}")
        if "cmap" in kwargs:
            settings["quiver"].update({"every arrow/.append style": "mapped color"})
            settings["point meta"] = r"\thisrow{c}"
        return self._plot(X, Y, **kwargs, settings=settings, cb = kwargs.get("cmap", None))

    def streamplot(self, x, y, u, v, density=1, linewidth=None, color=None, cmap=None, arrowsize=1, minlength=0.1, start_points=None, maxlength=4.0, integration_direction="both", broken_streamlines=True, integration_max_step_scale=1.0, integration_max_error_scale=1.0, num_arrows=1):
        from scipy.integrate import solve_ivp
        from scipy.interpolate import RegularGridInterpolator
        import numpy as _np
        from collections import defaultdict

        x_min, x_max = (x.min(), x.max())
        y_min, y_max = (y.min(), y.max())
        domain_dx = abs(x_max - x_min) if x_max != x_min else 1.0
        domain_dy = abs(y_max - y_min) if y_max != y_min else 1.0
        x_1d = _np.asarray(x[0, :] if x.ndim == 2 else x).flatten()
        y_1d = _np.asarray(y[:, 0] if y.ndim == 2 else y).flatten()
        x_1d_n = (x_1d - x_min) / domain_dx
        y_1d_n = (y_1d - y_min) / domain_dy
        interp_u = RegularGridInterpolator((x_1d_n, y_1d_n), u.T / domain_dx, bounds_error=False, fill_value=0.0)
        interp_v = RegularGridInterpolator((x_1d_n, y_1d_n), v.T / domain_dy, bounds_error=False, fill_value=0.0)
        start_points_set = start_points is not None
        if start_points is None:
            nx = int(10 * density)
            ny = int(10 * density)
            xs = _np.linspace(0, 1, nx + 1)
            ys = _np.linspace(0, 1, ny + 1)
            xc = 0.5 * (xs[:-1] + xs[1:])
            yc = 0.5 * (ys[:-1] + ys[1:])
            seed_x, seed_y = _np.meshgrid(xc, yc)
            seeds = _np.column_stack([seed_x.ravel(), seed_y.ravel()])
            if not broken_streamlines:
                dist_to_boundary = _np.minimum(
                    _np.minimum(seeds[:, 0], 1 - seeds[:, 0]),
                    _np.minimum(seeds[:, 1], 1 - seeds[:, 1])
                )
                sort_idx = _np.argsort(dist_to_boundary)
                seeds = seeds[sort_idx]
        else:
            seeds = _np.asarray(start_points).copy()
            seeds[:, 0] = (seeds[:, 0] - x_min) / domain_dx
            seeds[:, 1] = (seeds[:, 1] - y_min) / domain_dy

        if start_points_set and not broken_streamlines:
            ignore_length = True
            skip_used_starts = False
            terminate_on_used = False
            mark_used = False
        elif not start_points_set and broken_streamlines:
            ignore_length = False
            skip_used_starts = True
            terminate_on_used = True
            mark_used = True
        elif not start_points_set and not broken_streamlines:
            ignore_length = True
            skip_used_starts = True
            terminate_on_used = False
            mark_used = True
        else:
            ignore_length = False
            skip_used_starts = False
            terminate_on_used = True
            mark_used = True
        eff_maxlength = 1e6 if ignore_length else maxlength
        eff_minlength = 0.0 if ignore_length else minlength
        seed_used = _np.zeros(len(seeds), dtype=bool)
        current_line_seeds = _np.zeros(len(seeds), dtype=bool)
        nx_seed = int(10 * density)
        ny_seed = int(10 * density)
        dx_seed = 1.0 / nx_seed
        dy_seed = 1.0 / ny_seed
        R_SQ_THRESH = 0.0625
        closed_loop_start_guard = 2 * _np.sqrt(R_SQ_THRESH) * max(dx_seed, dy_seed)
        def integrate_seed(start_point, maxlength=100.0, max_step=0.05, direction='both'):
            x0, y0 = start_point
            eps = 1e-8
            def vector_field(s, state):
                px, py = state
                vel_x = float(interp_u((px, py)))
                vel_y = float(interp_v((px, py)))
                norm = _np.sqrt(vel_x**2 + vel_y**2 + eps)
                return [vel_x / norm, vel_y / norm]
            def out_of_bounds_event(s, state):
                px, py = state
                return min(px, 1 - px, py, 1 - py)
            out_of_bounds_event.terminal = True # type: ignore
            out_of_bounds_event.direction = -1  # type: ignore
            def stagnation_event(s, state):
                px, py = state
                speed = _np.hypot(float(interp_u((px, py))), float(interp_v((px, py))))
                return speed - 1e-4
            stagnation_event.terminal = True    # type: ignore
            stagnation_event.direction = -1     # type: ignore
            def closed_loop_event(s, state):
                if abs(s) < closed_loop_start_guard:
                    return 1.0
                px, py = state
                dist_sq = ((px - x0) / dx_seed)**2 + ((py - y0) / dy_seed)**2
                return dist_sq - R_SQ_THRESH
            closed_loop_event.terminal = True   # type: ignore
            closed_loop_event.direction = -1    # type: ignore
            def hit_used_seed_event(s, state):
                if not terminate_on_used:
                    return 1.0
                px, py = state
                mask = seed_used & (~current_line_seeds)
                if not _np.any(mask):
                    return 1.0
                dist_sq = ((px - seeds[mask, 0]) / dx_seed)**2 + ((py - seeds[mask, 1]) / dy_seed)**2
                return _np.min(dist_sq) - R_SQ_THRESH
            hit_used_seed_event.terminal = True # type: ignore
            hit_used_seed_event.direction = -1  # type: ignore
            base_events = [out_of_bounds_event, stagnation_event, closed_loop_event, hit_used_seed_event]
            def run_solver(s_end, extra_events=None):
                ev = base_events if extra_events is None else base_events + extra_events
                return solve_ivp(vector_field, (0.0, s_end), start_point, method='RK45', 
                                 max_step=max_step, events=ev, rtol=1e-6, atol=1e-4 * integration_max_error_scale * max_step, dense_output=True)
            def finalize_trajectory_and_mark(sol):
                if len(sol.t) == 0:
                    return _np.array([]), _np.array([]), False
                s_final = sol.t[-1]
                if s_final == 0:
                    return _np.array([x0]), _np.array([y0]), False
                s_eval = _np.linspace(0.0, s_final, max(50, int(abs(s_final) * 50)))
                dense_pts = sol.sol(s_eval)
                x_pts, y_pts = dense_pts[0], dense_pts[1]
                closed_at_seed = sol.t_events[2].size > 0
                is_closed = closed_at_seed
                if not is_closed:
                    cell_x = _np.sqrt(R_SQ_THRESH) * dx_seed
                    cell_y = _np.sqrt(R_SQ_THRESH) * dy_seed
                    min_loop_length = max(dx_seed, dy_seed)
                    visited = defaultdict(list)
                    for i, (px, py) in enumerate(zip(x_pts, y_pts)):
                        key = (int(px / cell_x), int(py / cell_y))
                        for gx in range(key[0] - 1, key[0] + 2):
                            for gy in range(key[1] - 1, key[1] + 2):
                                for j in visited.get((gx, gy), []):
                                    if abs(s_eval[i] - s_eval[j]) < min_loop_length:
                                        continue
                                    dist_sq = ((px - x_pts[j]) / dx_seed)**2 + ((py - y_pts[j]) / dy_seed)**2
                                    if dist_sq < R_SQ_THRESH:
                                        x_pts = x_pts[j:i + 1]
                                        y_pts = y_pts[j:i + 1]
                                        x_pts[-1] = x_pts[0]
                                        y_pts[-1] = y_pts[0]
                                        is_closed = True
                                        break
                                if is_closed:
                                    break
                            if is_closed:
                                break
                        if is_closed:
                            break
                        visited[key].append(i)
                if closed_at_seed:
                    x_pts = _np.append(x_pts, x0)
                    y_pts = _np.append(y_pts, y0)
                if mark_used:
                    for px, py in zip(x_pts, y_pts):
                        dist_sq = ((px - seeds[:, 0]) / dx_seed)**2 + ((py - seeds[:, 1]) / dy_seed)**2
                        close_seeds = dist_sq < R_SQ_THRESH
                        seed_used[close_seeds] = True
                        current_line_seeds[close_seeds] = True
                return x_pts, y_pts, is_closed
            if direction == 'forward':
                return finalize_trajectory_and_mark(run_solver(maxlength))
            elif direction == 'backward':
                return finalize_trajectory_and_mark(run_solver(-maxlength))
            elif direction == 'both':
                sol_fwd = run_solver(maxlength)
                x_fwd, y_fwd, is_closed_fwd = finalize_trajectory_and_mark(sol_fwd)
                if is_closed_fwd:
                    return x_fwd, y_fwd, True
                fwd_pts = _np.column_stack([x_fwd, y_fwd]) if len(x_fwd) > 5 else None
                def hit_fwd_line_event(s, state):
                    if fwd_pts is None or abs(s) < closed_loop_start_guard:
                        return 1.0
                    px, py = state
                    dist_sq = ((px - fwd_pts[:, 0]) / dx_seed)**2 + ((py - fwd_pts[:, 1]) / dy_seed)**2
                    return _np.min(dist_sq) - R_SQ_THRESH
                hit_fwd_line_event.terminal = True  # type: ignore
                hit_fwd_line_event.direction = -1   # type: ignore
                sol_bwd = run_solver(-maxlength, extra_events=[hit_fwd_line_event])
                x_bwd, y_bwd, is_closed_bwd = finalize_trajectory_and_mark(sol_bwd)
                hit_fwd_line = sol_bwd.t_events[4].size > 0 if len(sol_bwd.t_events) > 4 else False
                if is_closed_bwd:
                    return x_bwd[::-1], y_bwd[::-1], True
                if hit_fwd_line and fwd_pts is not None:
                    px, py = x_bwd[-1], y_bwd[-1]
                    dist_sq = ((px - fwd_pts[:, 0]) / dx_seed)**2 + ((py - fwd_pts[:, 1]) / dy_seed)**2
                    join_idx = int(_np.argmin(dist_sq))
                    x_fwd = x_fwd[:join_idx + 1]
                    y_fwd = y_fwd[:join_idx + 1]
                is_closed = hit_fwd_line
                if len(x_bwd) > 0 and len(x_fwd) > 0:
                    x_full = _np.concatenate([x_bwd[::-1], x_fwd[1:]])
                    y_full = _np.concatenate([y_bwd[::-1], y_fwd[1:]])
                elif len(x_bwd) > 0:
                    x_full, y_full = x_bwd[::-1], y_bwd[::-1]
                else:
                    x_full, y_full = x_fwd, y_fwd
                if is_closed and len(x_full) > 0:
                    x_full = _np.append(x_full, x_full[0])
                    y_full = _np.append(y_full, y_full[0])
                return x_full, y_full, is_closed
            else:
                raise ValueError(f"Invalid integration direction: {direction}")
        raw_candidates = []
        for seed_idx, seed in enumerate(seeds):
            if skip_used_starts and seed_used[seed_idx]:
                continue
            current_line_seeds.fill(False)
            x_raw, y_raw, is_closed = integrate_seed(seed, direction=integration_direction, maxlength=eff_maxlength, max_step=0.05 * integration_max_step_scale)
            if len(x_raw) > 1 and len(y_raw) > 1:
                arc_len = _np.sum(_np.hypot(_np.diff(x_raw), _np.diff(y_raw)))
                if arc_len >= eff_minlength:
                    raw_candidates.append((is_closed, arc_len, x_raw, y_raw))
        raw_candidates.sort(key=lambda item: (item[1], item[0]), reverse=True)
        grid_cell_size_x = dx_seed * 0.5
        grid_cell_size_y = dy_seed * 0.5
        spatial_grid = defaultdict(list)
        def get_grid_key(px, py):
            return int(px / grid_cell_size_x), int(py / grid_cell_size_y)
        def perp_dist(px, py, ax, ay, bx, by):
            npx, npy = px / dx_seed, py / dy_seed
            nax, nay = ax / dx_seed, ay / dy_seed
            nbx, nby = bx / dx_seed, by / dy_seed
            abx, aby = nbx - nax, nby - nay
            apx, apy = npx - nax, npy - nay
            ab_sq = abx**2 + aby**2
            if ab_sq == 0.0:
                return apx**2 + apy**2
            t = max(0.0, min(1.0, (apx * abx + apy * aby) / ab_sq))
            proj_x = nax + t * abx
            proj_y = nay + t * aby
            return (npx - proj_x)**2 + (npy - proj_y)**2
        def insert_segment(seg):
            ax, ay, bx, by = seg
            gx1, gy1 = get_grid_key(ax, ay)
            gx2, gy2 = get_grid_key(bx, by)
            for gx in range(min(gx1, gx2), max(gx1, gx2) + 1):
                for gy in range(min(gy1, gy2), max(gy1, gy2) + 1):
                    spatial_grid[(gx, gy)].append(seg)
        final_streamlines = []
        for is_closed, _, x_seg, y_seg in raw_candidates:
            if not terminate_on_used or len(spatial_grid) == 0:
                final_streamlines.append((x_seg, y_seg))
                for i in range(len(x_seg) - 1):
                    insert_segment((x_seg[i], y_seg[i], x_seg[i+1], y_seg[i+1]))
                continue
            stride = max(1, len(x_seg) // 60)
            check_indices = list(range(0, len(x_seg), stride))
            if check_indices[-1] != len(x_seg) - 1:
                check_indices.append(len(x_seg) - 1)
            valid_len = len(x_seg)
            for idx in check_indices:
                if idx == 0:
                    continue
                px, py = x_seg[idx], y_seg[idx]
                gx, gy = get_grid_key(px, py)
                candidate_segs = []
                for dgx in (-1, 0, 1):
                    for dgy in (-1, 0, 1):
                        candidate_segs.extend(spatial_grid.get((gx + dgx, gy + dgy), []))
                collision = False
                for ax, ay, bx, by in candidate_segs:
                    if perp_dist(px, py, ax, ay, bx, by) < 2 * R_SQ_THRESH:
                        collision = True
                        break
                if collision:
                    valid_len = idx
                    break
            if valid_len > 1:
                x_cut, y_cut = x_seg[:valid_len], y_seg[:valid_len]
                cropped_len = _np.sum(_np.hypot(_np.diff(x_cut), _np.diff(y_cut)))
                if cropped_len >= minlength:
                    final_streamlines.append((x_cut, y_cut))
                    for i in range(len(x_cut) - 1):
                        insert_segment((x_cut[i], y_cut[i], x_cut[i+1], y_cut[i+1]))
        lines = {0: []}
        st = {}
        settings: dict[str, Any] = {"streamplot": {}}
        for x_seg, y_seg in final_streamlines:
            x_plot = x_min + x_seg * (x_max - x_min)
            y_plot = y_min + y_seg * (y_max - y_min)
            if cmap is not None:
                points = _np.column_stack([x_seg, y_seg])
                vs = _np.hypot(interp_u(points) * domain_dx, interp_v(points) * domain_dy)
                lines[0].append(list(zip(x_plot, y_plot, vs)))
            else:
                lines[0].append(list(zip(x_plot, y_plot)))
        ol = None
        settings["empty line"] = "jump"
        if cmap is not None:
            vmin = 0
            vmax = _np.max(_np.hypot(u, v))
            cb = Colorbar(cmap=cmap, lower=vmin, upper=vmax)
            if self._cmap_bar.get(self._get_overlay(), None) is not None and self._cmap_bar[self._get_overlay()] != cb:
                self._get_free_overlay(cb=cb)
            ol = self._get_overlay()
            self._cmap_bar[ol] = cb
            settings["mesh"] = None
            settings["point meta"] = "explicit"
            st["color"] = True
        elif color is not None:
            st["c"] = color
        else:
            assert isinstance(self, Axes) or isinstance(self, Secondary)
            color = f"C{self._get_defcol()}"
            st["c"] = color
        if num_arrows > 0 and len(final_streamlines) > 0:
            arrow_x = []
            arrow_y = []
            arrow_u = []
            arrow_v = []
            arrow_c = []
            for x_seg, y_seg in final_streamlines:
                if len(x_seg) < 2:
                    continue
                step_lengths = _np.hypot(_np.diff(x_seg), _np.diff(y_seg))
                cum_len = _np.concatenate([[0.0], _np.cumsum(step_lengths)])
                total_len = cum_len[-1]
                if total_len == 0.0:
                    continue
                target_lens = _np.linspace(total_len / (num_arrows + 1), total_len * num_arrows / (num_arrows + 1), num_arrows)
                for t_len in target_lens:
                    idx = _np.searchsorted(cum_len, t_len) - 1
                    idx = max(0, min(idx, len(x_seg) - 2))
                    ds = cum_len[idx + 1] - cum_len[idx]
                    frac = (t_len - cum_len[idx]) / ds if ds > 0 else 0.0
                    px = x_seg[idx] + frac * (x_seg[idx + 1] - x_seg[idx])
                    py = y_seg[idx] + frac * (y_seg[idx + 1] - y_seg[idx])
                    pu = float(interp_u((px, py))) * domain_dx
                    pv = float(interp_v((px, py))) * domain_dy
                    p_norm = _np.hypot(pu, pv)
                    if p_norm > 1e-8:
                        arrow_x.append(x_min + px * (x_max - x_min))
                        arrow_y.append(y_min + py * (y_max - y_min))
                        arrow_u.append(pu / p_norm)
                        arrow_v.append(pv / p_norm)
                        arrow_c.append(p_norm)
            sc = 1e-2 * max(domain_dx, domain_dy)
            if len(arrow_x) > 0:
                if cmap is not None:
                    self.quiver(_np.array(arrow_x), _np.array(arrow_y), _np.array(arrow_u), _np.array(arrow_v), _np.array(arrow_c), scale=sc, pivot="middle", lw=arrowsize/2, cmap=cmap, vmin=0, vmax=_np.max(_np.hypot(u, v)))
                elif color is not None:
                    self.quiver(_np.array(arrow_x), _np.array(arrow_y), _np.array(arrow_u), _np.array(arrow_v), scale=sc, pivot="middle", lw=arrowsize/2, color=color)
        if linewidth is not None:
            st["lw"] = linewidth
        e = Single(self, lines, settings=settings, **st)
        if num_arrows > 0:
            i = len(self._elements[self._get_overlay()]) - 1
            if i < 0: i = 0
            self._elements[self._get_overlay()].insert(i, e)
        else:
            self._elements[self._get_overlay()].append(e)
        return e

    def contour(self, *args, **kwargs):
        kws = {"levels", "alpha", "cmap", "colors", "vmin", "vmax", "linewidth", "lw", "linestyle", "ls", "labels"}
        kwargs = self._check_kwargs("contour", kws, **kwargs)
        settings = {}
        st = {}
        X = Y = Z = None
        if len(args) == 1:
            Z = _np.atleast_2d(args[0])
            X, Y = _np.meshgrid(range(Z.shape[1]), range(Z.shape[0]))
        elif len(args) == 3:
            X, Y, Z = (_np.atleast_1d(a) for a in args)
        else:
            raise Warning("Invalid number of arguments for contour. Expected 1 or 3 arguments.")
        levels = kwargs.pop("levels", None)
        if levels is None:
            if "colors" in kwargs and isinstance(kwargs["colors"], list):
                levels = len(kwargs["colors"])
            else:
                levels = min(7, _np.sqrt(len(X.flatten()))//5)
        vmin = kwargs.pop("vmin", _np.min(Z))
        vmax = kwargs.pop("vmax", _np.max(Z))
        if isinstance(levels, int):
            levels = _np.linspace(vmin, vmax, 2*levels+1, endpoint=True)[1::2]
        cnts = {}
        for l in levels:
            cnts[l] = []
            contours = measure.find_contours(Z, level=l)
            for contour in contours:
                x_real = _np.interp(contour[:, 1], _np.arange(len(X[0])), X[0])
                y_real = _np.interp(contour[:, 0], _np.arange(len(Y)), Y[:, 0])
                points = list(zip(x_real, y_real))
                cnts[l].append(points)
        if "colors" in kwargs:
            colors = kwargs.pop("colors")
            if isinstance(colors, list):
                #trgts = None if _np.isclose(_np.min(_np.diff(levels)), _np.max(_np.diff(levels))) else levels
                kwargs["cmap"] = colors
                cb = Colorbar(cmap=colors, lower=vmin, upper=vmax, targets=levels)
            else:
                cb = None
                kwargs["color"] = colors
        else:
            cmap = kwargs.pop("cmap", "viridis")
            cb = Colorbar(cmap=cmap, lower=vmin, upper=vmax)
        if cb is not None:
            if self._cmap_bar.get(self._get_overlay(), None) is not None and self._cmap_bar[self._get_overlay()] != cb:
                self._get_free_overlay(cb=cb)
            self._cmap_bar[self._get_overlay()] = cb
        if not kwargs.pop("labels", False):
            st["labels"] = "false"
        settings["contour prepared"] = st if st else None
        e = Single(self, cnts, settings=settings, colorbar=cb, **kwargs)
        self._elements[self._get_overlay()].append(e)
        return e
                        
    def semilogy(self, x, y, *args, **kwargs):
        kws = {"fmt", "base", "alpha", "color", "c", "linestyle", "ls", "linewidth", "lw", "marker", "markersize", "ms", "label"}
        kwargs = self._check_kwargs("semilogy", kws, **kwargs)
        self._axis_options["ymode"] = "log"
        if "base" in kwargs:
            self._axis_options["log basis y"] = kwargs["base"]
        return self._plot(x, y, **kwargs)

    def errorbar(self, x, y, *args, **kwargs):
        kws = {"xerr", "yerr", "fmt", "alpha", "color", "c", "linestyle", "ls", "linewidth", "lw", "marker", "markersize", "ms", "label", "capsize", "ecolor", "elinewidth", "elinestyle"}
        kwargs = self._check_kwargs("errorbar", kws, **kwargs)
        if len(args) == 1:
            return self._plot(x, y, **kwargs, yerr=args[0])
        elif len(args) == 2:
            return self._plot(x, y, **kwargs, yerr=args[0], fmt=args[1])
        else:
            return self._plot(x, y, **kwargs)

    def stem(self, *args, **kwargs):
        kws = {"orientation", "linefmt", "markerfmt", "alpha", "color", "c", "linestyle", "ls", "linewidth", "lw", "marker", "markersize", "ms", "label"}
        kwargs = self._check_kwargs("stem", kws, **kwargs)
        if "linefmt" in kwargs:
            kwargs["fmt"] = kwargs.pop("linefmt")
        vert = True
        if len(args) == 1:
            y = args[0]
            x = range(len(y))
        elif len(args) == 2:
            x,y=args
        else:
            raise Warning("Invalid number of args for stem.")
        if "orientation" in kwargs:
            o = kwargs.pop("orientation")
            if o == "horizontal":
                vert = False
        if vert:
            return self._plot(x,y,settings={"ycomb": None}, **kwargs)
        else:
            return self._plot(y,x,settings={"xcomb": None}, **kwargs)

    def fill_between(self, x, y1, y2=None, **kwargs):
        kws = {"fmt", "alpha", "color", "c", "facecolor", "fc", "label", "hatch", "hatch_color", "hatch_linewidth", "hatch_distance"}
        kwargs = self._check_kwargs("fill_between", kws, **kwargs)
        def _check_instance(xs, ys, pname):
            for el in self._elements[self._get_overlay()]:
                if el._check_equal(xs,ys):
                    return el._try_set_pname(pname)
                else:
                    return None
        assert self._fig is not None
        self._fig._add_required_package("\\usepgfplotslibrary{fillbetween}")
        name1 = self._fig._get_free_path_name()
        name2 = self._fig._get_free_path_name()
        if isinstance(y1, (int, float)):
            y1 = _np.asarray([y1] * len(x))
        inst = _check_instance(x,y1,name1)
        if inst is None:
            self._plot(x,y1,path_name=name1, alpha=0)
        else:
            name1 = inst

        if y2 is not None:
            if isinstance(y2, (int, float)):
                y2 = _np.asarray([y2] * len(x))
            inst = _check_instance(x,y2,name2)
            if inst is None:
                self._plot(x,y2,path_name=name2, alpha=0)
            else:
                name2 = inst
        else:
            xs = [min(x), max(x)]
            ys = [0,0]
            inst = _check_instance(xs,ys,name2)
            if inst is None:
                self._plot(xs,ys,path_name=name2, alpha=0)
            else:
                name2 = inst
        if "facecolor" in kwargs or "fc" in kwargs:
            kwargs["color"] = kwargs.pop("facecolor", kwargs.pop("fc", None))
            kwargs.pop("fc", None)
        if not("color" in kwargs or "c" in kwargs):
            assert isinstance(self, Axes) or isinstance(self, Secondary)
            kwargs["color"] = f"C{self._get_defcol(1)}"            
        e = Graph(self, f"fill between [of={name1} and {name2}]",settings={}, xerr=None, yerr=None, **kwargs)
        self._elements[self._get_overlay()].append(e)
        return e

    def fill_betweenx(self, y, x1, x2=None, **kwargs):
        kws = {"fmt", "alpha", "color", "c", "facecolor", "fc", "label", "hatch", "hatch_color", "hatch_linewidth", "hatch_distance"}
        kwargs = self._check_kwargs("fill_between", kws, **kwargs)
        def _check_instance(xs, ys, pname):
            for el in self._elements[self._get_overlay()]:
                if el._check_equal(xs,ys):
                    return el._try_set_pname(pname)
                else:
                    return None
        assert self._fig is not None
        self._fig._add_required_package("\\usepgfplotslibrary{fillbetween}")
        name1 = self._fig._get_free_path_name()
        name2 = self._fig._get_free_path_name()
        if isinstance(x1, (int, float)):
            x1 = _np.asarray([x1] * len(y))
        inst = _check_instance(x1,y,name1)
        if inst is None:
            self._plot(x1,y,path_name=name1, alpha=0)
        else:
            name1 = inst

        if x2 is not None:
            if isinstance(x2, (int, float)):
                x2 = _np.asarray([x2] * len(y))
            inst = _check_instance(x2,y,name2)
            if inst is None:
                self._plot(x2,y,path_name=name2, alpha=0)
            else:
                name2 = inst
        else:
            xs = [0, 0]
            ys = [min(y), max(y)]
            inst = _check_instance(xs,ys,name2)
            if inst is None:
                self._plot(xs,ys,path_name=name2, alpha=0)
            else:
                name2 = inst
        if "facecolor" in kwargs or "fc" in kwargs:
            kwargs["color"] = kwargs.pop("facecolor", kwargs.pop("fc", None))
            kwargs.pop("fc", None)
        if not("color" in kwargs or "c" in kwargs):
            assert isinstance(self, Axes) or isinstance(self, Secondary)
            kwargs["color"] = f"C{self._get_defcol(1)}"            
        e = Graph(self, f"fill between [of={name1} and {name2}]",settings={}, xerr=None, yerr=None, **kwargs)
        self._elements[self._get_overlay()].append(e)
        return e
        
    def hlines(self, y, xmin, xmax, colors="k", linestyles="solid", **kwargs):
        kws = {"label", "color", "c", "linewidth", "lw", "linestyle", "ls", "alpha"}
        kwargs = self._check_kwargs("hlines", kws, **kwargs)
        def _pad_or_truncate(some_list, target_len):
            return some_list[:target_len] + [some_list[-1]]*(target_len - len(some_list))
        def _to_list(x):
            if x is None:
                return []
            if isinstance(x, (int, float, str)):
                return [x]
            return list(x)
        ys = _to_list(y)
        colors = kwargs.pop("c", kwargs.pop("color", colors))
        linestyles = kwargs.pop("ls", kwargs.pop("linestyle", linestyles))
        xmins = _pad_or_truncate(_to_list(xmin), len(ys))
        xmaxs = _pad_or_truncate(_to_list(xmax), len(ys))
        colorss = _pad_or_truncate(_to_list(colors), len(ys))
        lss = _pad_or_truncate(_to_list(linestyles), len(ys))
        st = {}
        for k in kws - {"label"}:
            if k in kwargs:
                st[k] = kwargs.pop(k)
        output = []
        for i in range(len(ys)):
            if i == 0 and "label" in kwargs:
                output.append(self._plot([xmins[i], xmaxs[i]], [ys[i]]*2, None, None, None, c=colorss[i], ls=lss[i], label=kwargs["label"], **st))
            else:
                output.append(self._plot([xmins[i], xmaxs[i]], [ys[i]]*2, None, None, None, c=colorss[i], ls=lss[i], **st))
        return output

    def vlines(self, x, ymin, ymax, colors="k", linestyles="solid", **kwargs):
        kws = {"label", "color", "c", "linewidth", "lw", "linestyle", "ls", "alpha"}
        kwargs = self._check_kwargs("vlines", kws, **kwargs)
        def _pad_or_truncate(some_list, target_len):
            return some_list[:target_len] + [some_list[-1]]*(target_len - len(some_list))
        def _to_list(x):
            if x is None:
                return []
            if isinstance(x, (int, float, str)):
                return [x]
            return list(x)
        xs = _to_list(x)
        colors = kwargs.pop("c", kwargs.pop("color", colors))
        linestyles = kwargs.pop("ls", kwargs.pop("linestyle", linestyles))
        ymins = _pad_or_truncate(_to_list(ymin), len(xs))
        ymaxs = _pad_or_truncate(_to_list(ymax), len(xs))
        colorss = _pad_or_truncate(_to_list(colors), len(xs))
        lss = _pad_or_truncate(_to_list(linestyles), len(xs))
        st = {}
        for k in kws - {"label"}:
            if k in kwargs:
                st[k] = kwargs.pop(k)
        output = []
        for i in range(len(xs)):
            if i == 0 and "label" in kwargs:
                output.append(self._plot([xs[i]]*2, [ymins[i], ymaxs[i]], None, None, None, c=colorss[i], ls=lss[i], label=kwargs["label"], **st))
            else:
                output.append(self._plot([xs[i]]*2, [ymins[i], ymaxs[i]], None, None, None, c=colorss[i], ls=lss[i], **st))
        return output

    def hist(self, x, bins=10, density=False,**kwargs):
        kws = {"alpha", "color", "c", "label", "facecolor", "fc", "edgecolor", "ec", "orientation", "rwidth", "cumulative", "range", "histtype", "weights", "cumulative", "align", "stacked", "fill", "hatch", "hatch_color", "hatch_linewidth", "hatch_distance"}
        kwargs = self._check_kwargs("hist", kws, **kwargs)
        if isinstance(x, (list, tuple)) and len(x) > 0 and isinstance(x[0], (list, tuple, _np.ndarray)):
            try:
                datasets = [_np.asarray(ds, dtype=_np.float64) for ds in x]
                if any(ds.ndim != 1 for ds in datasets):
                    raise ValueError("Nested datasets must all be 1-dimensional.")
            except (ValueError, TypeError):
                x_arr = _np.asarray(x)
                if x_arr.ndim == 2:
                    datasets = [col for col in x_arr.T]
                else:
                    raise ValueError("Invalid dataset structure.")
        else:
            x_arr = _np.asarray(x)
            if x_arr.ndim == 1:
                datasets = [x_arr]
            elif x_arr.ndim == 2:
                datasets = [col for col in x_arr.T]
            else:
                raise ValueError(f"Input must be 1D or 2D, got {x_arr.ndim}D.")

        stack = kwargs.pop("stacked", False)
        datas = {}
        for kw in ["alpha", "color", "c", "facecolor", "fc", "edgecolor", "ec", "label", "hatch", "hatch_color", "hatch_linewidth", "hatch_distance"]:
            if kw in kwargs:
                if isinstance(kwargs[kw], (list)):
                    if len(kwargs[kw]) != len(datasets):
                        raise Warning(f"Length of {kw} does not match number of datasets.")
                    prop = kwargs.pop(kw)
                else:
                    prop = [kwargs.pop(kw)] * len(datasets)
                for i in range(len(datasets)):
                    if i not in datas:
                        datas[i] = {}
                    datas[i][kw] = prop[i]
        all_data = _np.concatenate(datasets)
        edges = _np.histogram_bin_edges(all_data, bins=bins, weights=kwargs.get("weights", None), range=kwargs.get("range", None))
        widths = edges[1:] - edges[:-1]
        offset = 0
        settings = {}
        if "rwidth" not in kwargs:
            kwargs["rwidth"] = 1
        orientation = kwargs.pop("orientation", "vertical")
        hist_type = kwargs.pop("histtype", "bar")
        if hist_type not in ["bar", "barstacked", "step", "stepfilled"]:
            raise Warning(f"Invalid histtype: {hist_type}.")
        if hist_type == "barstacked":
            stack = True
            hist_type = "bar"
        elif hist_type == "stepfilled":
            hist_type = "bar"
            kwargs["rwidth"] = 1
        elif hist_type == "step":
            kwargs["rwidth"] = 1
        intervals = False
        if ("rwidth" in kwargs or (len(datasets) > 1 and not stack)) and isinstance(bins, int):
            if stack or len(datasets) == 1:
                settings["thickness"] = widths.mean()*kwargs['rwidth']
            else:
                if "rwidth" in kwargs:
                    settings["thickness"] = widths.mean()*kwargs['rwidth']/(len(datasets)+1)
                    offset = widths.mean() * kwargs['rwidth'] / (len(datasets) + 1)
                else:
                    settings["thickness"] = widths.mean()/(len(datasets)+1)
                    offset = widths.mean() / (len(datasets) + 1)
        else:
            intervals = True
        base_settings = settings.copy()
        outputs = []
        totals, _ = _np.histogram(all_data, edges, density=False, weights=kwargs.get("weights", None), range=kwargs.get("range", None))
        tot_sum = totals.sum()
        align = kwargs.pop("align", "mid")
        if align not in ["left", "mid", "right"]:
            raise Warning(f"Invalid align: {align}. Must be 'left', 'mid', or 'right'.")
        bottom = None
        old_counts = _np.zeros(len(edges)-1, dtype=_np.float64)
        
        for i in range(len(datasets)):
            data = datasets[i]
            settings = base_settings.copy()
            kws = datas.get(i, {})
            passing_args = ["facecolor", "fc", "color", "c", "edgecolor", "ec", "label", "hatch", "hatch_color", "hatch_linewidth", "hatch_distance", "alpha"]
            for a in passing_args:
                if a in kws:
                    settings[a] = kws[a]
            counts, _ = _np.histogram(data, edges, density=density, weights=kwargs.get("weights", None), range=kwargs.get("range", None))
            if intervals and "rwidth" in kwargs:
                ws = widths
                if align == "mid":
                    xs = edges[:-1] + widths * (1-kwargs["rwidth"])/2
                    ws = widths * kwargs["rwidth"]
                elif align == "left":
                    xs = edges[:-1]
                    ws = widths * kwargs["rwidth"]
                else: # align == "right"
                    xs = edges[1:] - widths * kwargs["rwidth"]
                    ws = widths * kwargs["rwidth"]

                if self._check_approximate_equal(ws, ws[0]*_np.ones_like(ws)):
                    ws = float(ws[0])
                settings["thickness"] = ws
            else:
                xs = (edges[:-1] + edges[1:]) / 2
            if offset > 0:
                settings["group_offset"] = f"{offset*(i - len(datasets)/2 + 0.5)}"
            if "cumulative" in kwargs and kwargs["cumulative"]:
                counts = _np.cumsum(counts)
            if stack:
                if density:
                    set_counts, _ = _np.histogram(data, edges, density=False, weights=kwargs.get("weights", None), range=kwargs.get("range", None))
                    counts = counts * _np.sum(set_counts) / tot_sum
                counts = _np.asarray(counts, dtype=_np.float64)
                new_counts = counts + old_counts
                bottom = old_counts.copy()
                old_counts = new_counts.copy()
            if intervals:
                settings["align"] = "edge"
            else:
                settings["align"] = "center"
                if align == "left":
                    xs += widths.mean()*kwargs.get("rwidth", 1)/2
                elif align == "right":
                    xs -= widths.mean()*kwargs.get("rwidth", 1)/2
            if hist_type == "step":
                    if stack:
                        counts += old_counts
                        old_counts = counts.copy()
                    settings.pop("facecolor", None)
                    settings.pop("fc", None)
                    settings.pop("fill", None)
                    settings.pop("thickness", None)
                    settings.pop("align", None)
                    if orientation == "horizontal":
                        e = self.step([0] + list(counts) + [0], [edges[0]] + list(edges), where="post", **settings)
                    else:
                        e = self.step([edges[0]] + list(edges), [0] + list(counts) + [0], where="pre", **settings)
                    outputs.append(e)
            else:
                if bottom is not None:
                    settings["edge"] = bottom
                if orientation == "horizontal":
                    settings["orientation"] = "horizontal"
                e = self._common_bar(xs, counts, settings=settings, **settings)
                outputs.append(e)
        return outputs

    def bar(self, x, height, width=0.8, bottom=None, **kwargs):
        kws = {"alpha", "align", "color", "c", "facecolor", "fc", "edgecolor", "ec", "linewidth", "lw", "tick_label", "label", "xerr", "yerr", "ecolor", "capsize", "hatch", "hatch_color", "hatch_linewidth", "hatch_distance", "tick_label"}
        kwargs = self._check_kwargs("bar", kws, **kwargs)
        kwargs["width"] = width
        if bottom is not None:
            kwargs["bottom"] = bottom
        if "width" in kwargs:
            kwargs["thickness"] = kwargs.pop("width")
        kwargs["edge"] = kwargs.pop("bottom", 0)

        return self._common_bar(x, height, orientation="vertical", **kwargs)

    def barh(self, y, width, height=0.8, left=None, **kwargs):
        kws = {"alpha", "align", "color", "c", "facecolor", "fc", "edgecolor", "ec", "linewidth", "lw", "tick_label", "label", "xerr", "yerr", "ecolor", "capsize", "hatch", "hatch_color", "hatch_linewidth", "hatch_distance"}
        kwargs = self._check_kwargs("barh", kws, **kwargs)
        kwargs["height"] = height
        if left is not None:
            kwargs["left"] = left
        if "height" in kwargs:
            kwargs["thickness"] = kwargs.pop("height")
        kwargs["edge"] = kwargs.pop("left", 0)

        return self._common_bar(y, width, orientation="horizontal", **kwargs)

    def grouped_bar(self, heights, **kwargs):
        kws = {"positions", "tick_labels", "labels", "group_spacing", "bar_spacing", "orientation", "colors", "alpha", "edgecolor", "ec", "facecolor", "fc", "linewidth", "lw", "linestyle", "ls", "hatch", "hatch_color", "hatch_linewidth", "hatch_distance"}
        kwargs = self._check_kwargs("grouped_bar", kws, **kwargs)
        if isinstance(heights, dict):
            if "labels" not in kwargs:
                kwargs["labels"] = list(heights.keys())
            heights = list(heights.values())
        if isinstance(heights, (list, tuple)) and len(heights) > 0 and isinstance(heights[0], (list, tuple, _np.ndarray)):
            try:
                datasets = [_np.asarray(ds, dtype=_np.float64) for ds in heights]
                if any(ds.ndim != 1 for ds in datasets):
                    raise ValueError("Nested datasets must all be 1-dimensional.")
            except (ValueError, TypeError):
                h_arr = _np.asarray(heights)
                if h_arr.ndim == 2:
                    datasets = [h_arr[:, i] for i in range(h_arr.shape[1])] #pyright: ignore reportGeneralTypeIssues
                else:
                    raise ValueError("Invalid dataset structure.")
        else:
            h_arr = _np.asarray(heights)
            if h_arr.ndim == 1:
                datasets = [h_arr]
            elif h_arr.ndim == 2:
                datasets = [h_arr[:, i] for i in range(h_arr.shape[1])] #pyright: ignore reportGeneralTypeIssues
            else:
                raise ValueError(f"Input must be 1D or 2D, got {h_arr.ndim}D.")

        xs = kwargs.pop("positions", range(len(datasets)))
        if len(xs) != len(datasets[0]):
            raise Warning(f"Length of positions ({len(xs)}) does not match length of datasets ({len(datasets)}).")
        if _np.diff(xs).min() != _np.diff(xs).max():
            raise Warning("Positions must be equidistant.")
        dist = _np.diff(xs).min()
        settings = {}
        if "rwidth" not in kwargs:
            kwargs["rwidth"] = 1
        orientation = kwargs.pop("orientation", "vertical")
        group_spacing = kwargs.pop("group_spacing", 1.5)
        bar_spacing = kwargs.pop("bar_spacing", 0.0)
        bar_widths_num = len(datasets) * (1 + bar_spacing) + group_spacing
        bar_width = dist / bar_widths_num
        settings["thickness"] = bar_width

        if "tick_labels" in kwargs:
            tick_labels = kwargs.pop("tick_labels")
            if len(tick_labels) != len(xs):
                raise Warning("Length of tick_labels does not match length of positions.")
            if orientation == "vertical":
                if isinstance(self, Axes):
                    self.set_xticks(xs, tick_labels)
                elif isinstance(self, Secondary):
                    self._primary.set_xticks(xs, tick_labels)
            else:
                self.set_yticks(xs, tick_labels)

        datas = {}
        for kw in ["colors", "alpha", "facecolor", "fc", "edgecolor", "ec", "labels", "linestyle", "ls", "hatch", "hatch_color", "hatch_linewidth", "hatch_distance"]:
            if kw in kwargs:
                if isinstance(kwargs[kw], (list)):
                    if len(kwargs[kw]) != len(datasets):
                        raise Warning(f"Length of {kw} does not match number of datasets.")
                    prop = kwargs.pop(kw)
                else:
                    prop = [kwargs.pop(kw)] * len(datasets)
                for i in range(len(datasets)):
                    if i not in datas:
                        datas[i] = {}
                    datas[i][kw.removesuffix("s")] = prop[i]
        base_settings = settings.copy()
        bars = []
        for i in range(len(datasets)):
            offset = (i - len(datasets)/2 + 0.5) * bar_width * (1 + bar_spacing)
            data = datasets[i]
            settings = base_settings.copy()
            kws = datas.get(i, {})
            passing_args = ["alpha", "facecolor", "fc", "color", "c", "edgecolor", "ec", "label", "hatch", "hatch_color", "hatch_linewidth", "hatch_distance"]
            for a in passing_args:
                if a in kws:
                    settings[a] = kws[a]
            bars.append(self._common_bar(xs, data, orientation=orientation, **settings, group_offset=offset))   
        return bars         

    def _common_bar(self, k, v, orientation="vertical", **kwargs):
        #if orientation == "vertical":
        #    self._int_ymax = self._int_ymin = 0
        #else:
        #    self._int_xmax = self._int_xmin = 0
        settings = {}
        element_args = {}
        bar_type = None
        overlay = None
        if isinstance(k, (int,float)):
            k = _np.asarray([k])
        else:
            k = _np.asarray(k)
        def set_tick_labels(labels):
            if orientation == "vertical":
                if isinstance(self, Axes):
                    self.set_xticks(k, labels)
                elif isinstance(self, Secondary):
                    self._primary.set_xticks(k, labels)
            else:
                if isinstance(self, Axes):
                    self.set_yticks(k, labels)
                elif isinstance(self, Secondary):
                    self._primary.set_yticks(k, labels)
        if isinstance(k[0], str):
            labels = k
            k = range(len(labels))
            set_tick_labels(labels)
        elif "tick_label" in kwargs:
            labels = kwargs.pop("tick_label")
            if len(labels) != len(k):
                raise Warning("Length of tick_label does not match length of values.")
            set_tick_labels(labels)
        k = _np.asarray(k, dtype=_np.float64)
        if isinstance(v, (int, float)):
            v = _np.asarray([v], dtype=_np.float64)
        else:
            v = _np.asarray(v, dtype=_np.float64)
        edge = kwargs.pop("edge", 0)
        thickness = kwargs.pop("thickness", 0.8)
        align = kwargs.pop("align", "center")
        if isinstance(edge, (int, float)):
            edge = _np.asarray([edge] * len(v))
        else:
            edge = _np.asarray(edge)
        const_thick = isinstance(thickness, float | int)
        if const_thick:
            settings["bar width"] = thickness
            offset = kwargs.pop("group_offset", 0)
            if isinstance(offset, float | int):
                k = k + _np.array([offset] * len(k), dtype=_np.float64)
            else:
                k = k + _np.asarray(offset, dtype=_np.float64)
            if align == "edge":
                if const_thick:
                    k = k + _np.asarray([thickness/2] * len(k))
                else:
                    k = k + _np.asarray(thickness)/2
        else:
            coordinates, values = [], []
            thickness = _np.asarray(thickness)
            for i in range(len(k)):
                if align == "edge":
                    coordinates.append(k[i])
                    coordinates.append(k[i] + thickness[i])
                else:
                    coordinates.append(k[i] - thickness[i]/2)
                    coordinates.append(k[i] + thickness[i]/2)
                if i < len(v):
                    values.append(v[i])
                else:
                    values.append(0)
                values.append(0)
            k, v = _np.asarray(coordinates), _np.asarray(values)
        if const_thick:
            bar_type = "ybar" if orientation == "vertical" else "xbar"
        else:
            bar_type = "ybar interval" if orientation == "vertical" else "xbar interval"
        settings[bar_type] = None
        levels = edge + v
        m, M = min(levels), max(levels)
        self._update_levels("ymin" if orientation == "vertical" else "xmin", min(m, 0))
        self._update_levels("ymax" if orientation == "vertical" else "xmax", M)

        is_polar = False                                                    ## Temporary fix, needs proper implementation to fix edges and alignment in general cases for polar plots.
        if isinstance(self, Axes): 
            if self._projection=="polar": is_polar = True
        elif isinstance(self, Secondary): 
            if self._primary._projection=="polar": is_polar = True
        if is_polar:
            k = _np.repeat(k, 3)[1:-1]
            v = _np.repeat(v, 3)[:-2]
            v[::3] = 0
            v[0] = 0

        if _np.count_nonzero(edge) > 0:
            lower = self._get_overlay()
            if bar_type + " stacked" in self._overlay_special.get(lower, {}):
                bedx = _np.zeros_like(edge, dtype=_np.float64)
                bedy = _np.zeros_like(edge, dtype=_np.float64)
                for el in self._elements[lower]:
                    if orientation == "vertical":
                        bedx = el._get_points()[0] if el._get_points()[0] is not None else 0
                        bedy += el._get_points()[1] if el._get_points()[1] is not None else 0
                    else:
                        bedy = el._get_points()[0] if el._get_points()[0] is not None else 0
                        bedx += el._get_points()[1] if el._get_points()[1] is not None else 0
                if orientation == "vertical":
                    if self._check_approximate_equal(bedx, k) and self._check_approximate_equal(bedy, edge):
                        overlay = lower
                else:
                    if self._check_approximate_equal(bedy, k) and self._check_approximate_equal(bedx, edge):
                        overlay = lower
            if overlay is None:
                if len(self._elements[self._get_overlay()]) > 0 and self._elements[self._get_overlay()][-1]._check_equal(k, edge):
                    if len(self._elements[lower]) == 1:
                        if lower not in self._overlay_special:
                            self._overlay_special[lower] = {}
                        self._overlay_special[lower].update({bar_type + " stacked": None})
                        overlay = lower
                    else:
                        current = self._get_free_overlay()
                        self._elements[current].append(self._elements[lower].pop()) # move the stacking bed to new overlay
                        self._overlay_special[current] = {bar_type + " stacked": None}
                        overlay = current
                else: # no bed, plot invisible bed
                    current = self._get_free_overlay()
                    self._overlay_special[current] = {bar_type + " stacked": None}
                    self._plot(k, edge, alpha=0)
                    overlay = current

        fill = kwargs.pop("facecolor", kwargs.pop("fc", kwargs.pop("color", kwargs.pop("c", None))))
        draw = kwargs.pop("edgecolor", kwargs.pop("ec", None))
        opacity = kwargs.pop("alpha", 1)
        if opacity != 1:
            element_args["alpha"] = opacity
        if fill:
            fill = self._match_color(fill)
        settings["fill"] = fill
        if draw:
            draw = self._match_color(draw)
            settings["draw"] = draw
        else:
            settings["draw"] = "none"
        for kw in ["label", "hatch", "hatch_color", "hatch_linewidth", "hatch_distance", "ecolor", "capsize"]:
            if kw in kwargs:
                element_args[kw] = kwargs.pop(kw)
        note = ",\n".join([self._parse_entry(k, v) for k, v in self._overlay_special.get(overlay, {}).items()]) if overlay in self._overlay_special else None
        if "label" in element_args:
            if orientation == "vertical":
                settings["ybar legend"] = None
            else:
                settings["xbar legend"] = None
            settings[bar_type] = None
        if is_polar:
            for q in ["ybar", "xbar", "ybar interval", "xbar interval"]:
                settings.pop(q, None)
            note = ""
        return self._plot(k, v, yerr=kwargs.get("yerr", None), xerr=kwargs.get("xerr", None), overlay=overlay, settings=settings, note=note, **element_args)

    def bar_label(self, container, labels=None, **kwargs):
        kws = {"alpha", "color", "c", "fontsize", "rotation", "fmt", "padding"}
        kwargs = self._check_kwargs("bar_label", kws, **kwargs)
        if not isinstance(container, Graph):
            raise Warning("Container must be a Graph object.")
        if labels is not None and labels != []:
            if len(labels) != len(container._x):
                raise Warning("Length of labels does not match number of bars.")  

        if "color" in kwargs or "c" in kwargs:
            c = kwargs.pop("color", kwargs.pop("c", None))
            kwargs["color_parsed"] = self._match_color(c)
        if "alpha" in kwargs:
            kwargs["opacity"] = kwargs.pop("alpha")
        if "fontsize" in kwargs:
            kwargs["fontsize_parsed"] = self._tex_fontsize(kwargs["fontsize"])
        o = self._get_element_overlay(container)
        if o not in self._bar_labels:
            self._bar_labels[o] = {}
        if labels != []:
            if labels is None:
                labels = container._y
            fmt = kwargs.pop("fmt", "%g")
            if not isinstance(fmt, str):
                raise Warning("fmt must be a string.")
            def format_label(q):
                if "{" in fmt and "}" in fmt:
                    return fmt.format(q)
                return fmt % q
            labels = [format_label(q) if isinstance(q, (int, float)) else q for q in labels]
            cleaned = ["".join(c for c in s if c.isdigit() or c in ".-") for s in labels]
            parsed = _np.array(cleaned, dtype=float)
            all_match = _np.allclose(container._y, parsed)
            if all_match:
                labels = None
        if labels is not None and labels != []:
            container._add_meta_column(labels)
        self._bar_labels[self._get_element_overlay(container)][container] = kwargs | {"bar_labels": labels}

    def stackplot(self, x, *args, **kwargs):
        kws = {"baseline", "labels", "colors", "alpha", "facecolor", "fc", "edgecolor", "ec", "linewidth", "lw", "linestyle", "ls", "hatch", "hatch_color", "hatch_linewidth", "hatch_distance"}
        kwargs = self._check_kwargs("stackplot", kws, **kwargs)
        n = len(x)
        x = _np.asarray(x, dtype=_np.float64)
        if len(args) == 1:
            y = list(args[0])
        else:
            y = list(args)
        if isinstance(list(y)[0], int | float):
            y = [list(y)]
        y = _np.asarray(y, dtype=_np.float64)
        base_set = kwargs.pop("baseline", "zero")
        if base_set not in ["zero", "sym", "wiggle", "weighted_wiggle"]:
            raise Warning(f"Invalid baseline: {base_set}. Must be one of 'zero', 'sym', 'wiggle', or 'weighted_wiggle'.")
        if base_set == "zero":
            baseline = _np.zeros(n, dtype=_np.float64)
        elif base_set == "sym":
            baseline = -_np.sum(y, axis=0)/2
        elif base_set == "wiggle": # from matplotlib source
            m = y.shape[0]
            baseline = (y * (m - 0.5 - _np.arange(m)[:, None])).sum(0)
            baseline /= -m
        else: # weighted_wiggle; from matplotlib source
            total = _np.sum(y, 0)
            inv_total = _np.zeros_like(total)
            mask = total > 0
            inv_total[mask] = 1.0 / total[mask]
            increase = _np.hstack((y[:, 0:1], _np.diff(y)))
            below_size = total - _np.cumsum(y, axis=0, dtype=_np.promote_types(y.dtype, _np.float32))
            below_size += 0.5 * y
            move_up = below_size * inv_total
            move_up[:, 0] = 0.5
            center = (move_up - 0.5) * increase
            center = _np.cumsum(center.sum(0))
            baseline = center - 0.5 * total
        overlay = self._get_free_overlay()
        self._overlay_special[overlay] = {"stack plots": "y", "area style": None}
        if base_set != "zero":
            self._plot(x, baseline, overlay=overlay, alpha=0, settings={"stackplot": {}})
        datas = {}
        for kw in ["labels", "colors", "alpha", "facecolor", "fc", "edgecolor", "ec", "linewidth", "lw", "linestyle", "ls", "hatch", "hatch_color", "hatch_linewidth", "hatch_distance"]:
            if kw in kwargs:
                prop = kwargs.pop(kw)
                try:
                    prop = list(prop)
                except: pass
                if isinstance(prop, (list, tuple)):
                    if len(prop) != len(y):
                        raise Warning(f"Length of {kw} does not match number of datasets.")
                else:
                    prop = [prop] * len(y)
                datas[kw.removesuffix("s")] = prop
        if "label" in datas:
            self._overlay_special[overlay]["area legend"] = None
        output = []
        for i in range(len(y)):
            kws = {kw: datas[kw][i] for kw in datas}
            kws["_endnotes"] = r"\closedcycle"
            output.append(self._plot(x, y[i], overlay=overlay, settings={"fill": None, "stackplot": {}}, **kws))
        return output

    def step(self, x, y, *args, **kwargs):
        kws = {"fmt", "alpha", "color", "c", "linestyle", "ls", "linewidth", "lw", "marker", "markersize", "ms", "label", "where"}
        kwargs = self._check_kwargs("step", kws, **kwargs)
        WHERE_DICT = {"pre": "left", "post": "right", "mid": "mid"}
        where = WHERE_DICT.get(kwargs.pop("where", "pre"), None)
        settings = {f"const plot mark {where}": None}
        if len(args) == 1:
            kwargs["fmt"] = args[0]
        return self._plot(x,y,settings=settings, **kwargs)

    def ecdf(self, x, weights=None, *, complementary=False, orientation="vertical", compress=False, **kwargs):
        kws = {"fmt", "alpha", "color", "c", "linestyle", "ls", "linewidth", "lw", "marker", "markersize", "ms", "label"}
        kwargs = self._check_kwargs("ecdf", kws, **kwargs)
        x = _np.asarray(x)
        if _np.isnan(x).any():
            raise ValueError("Input data contains NaN values.")
        sort_ind = _np.argsort(x)
        x = x[sort_ind]
        if weights is None:
            cum_weights = (1 + _np.arange(len(x))) / len(x)
        else:
            weights = _np.take(weights, sort_ind)
            cum_weights = _np.cumsum(weights / _np.sum(weights))
        if compress:
            compress_idxs = [0, *(x[:-1] != x[1:]).nonzero()[0] + 1]
            x = x[compress_idxs]
            cum_weights = cum_weights[compress_idxs]
        if orientation == "horizontal":
            x, cum_weights = cum_weights, x
        if complementary:
            cum_weights = 1 - cum_weights
        return self.plot(x, cum_weights, **kwargs)

    def _fft_core(self, x_win, n, sides, Fs) -> tuple[_np.ndarray, _np.ndarray]:
        if sides == "onesided":
            return _np.fft.rfft(x_win, n=n), _np.fft.rfftfreq(n, d=1.0 / Fs)
        X, freqs = _np.fft.fft(x_win, n=n), _np.fft.fftfreq(n, d=1.0 / Fs)
        return (_np.fft.fftshift(X), _np.fft.fftshift(freqs)) if sides == "twosided" else (X, freqs)

    def _get_window(self, window, NFFT) -> _np.ndarray:
        if window is None:
            return _np.hanning(NFFT)
        win = _np.asarray(window(_np.ones(NFFT)) if callable(window) else window)
        if len(win) != NFFT:
            raise ValueError(f"Window length ({len(win)}) must equal NFFT ({NFFT})")
        return win

    def _apply_detrend(self, s, detrend) -> _np.ndarray:
        if detrend in (None, "none"):
            return s
        if detrend == "mean":
            return s - _np.mean(s)
        if detrend == "linear":
            t = _np.arange(len(s), dtype=_np.float64)
            return s - _np.polyval(_np.polyfit(t, s, 1), t)
        if callable(detrend):
            d = detrend(s)
            assert isinstance(d, _np.ndarray) and d.shape == s.shape, "Detrending function must return an array of the same shape as input."
            return d
        raise ValueError(f"Unknown detrend option: {detrend}")

    def _spect_helper(self, x, Fs=2.0, Fc=0.0, window=None, pad_to=None, sides="default"):
        x = _np.asarray(x)
        Fs, Fc, n_fft = float(Fs or 2.0), float(Fc or 0.0), pad_to or len(x)
        sides = ("onesided" if _np.isrealobj(x) else "twosided") if sides == "default" else sides
        win = self._get_window(window, len(x))
        X, freqs = self._fft_core(x * win, n_fft, sides, Fs)
        return X, freqs + Fc, win, sides, n_fft

    def _plot_spectrum(self, name, x, mode, ylabel, Fs=2.0, Fc=0.0, window=None, pad_to=None, sides="default", scale=None, **kwargs):
        kws = {"alpha", "color", "c", "linestyle", "ls", "linewidth", "lw", "marker", "markersize", "ms", "label"}
        kwargs = self._check_kwargs(name, kws, **kwargs)
        X, freqs, win, sides, n_fft = self._spect_helper(x, Fs=Fs, Fc=Fc, window=window, pad_to=pad_to, sides=sides)
        if mode == "mag":
            y = _np.abs(X) / _np.abs(win).sum()
            if sides == "onesided":
                y[1 : None if n_fft % 2 else -1] *= 2.0
            if scale == "dB":
                y, ylabel = 20 * _np.log10(y), "Magnitude (dB)"
        elif mode == "phase":
            y = _np.unwrap(_np.angle(X))
        else:  # angle
            y = _np.angle(X)
        self.set_ylabel(ylabel)
        if isinstance(self, Axes):
            self.set_xlabel("Frequency")
        return y, freqs, self.plot(freqs, y, **kwargs)

    def magnitude_spectrum(self, x, *, Fs=2.0, Fc=0.0, window=None, pad_to=None, sides="default", scale=None, **kwargs):
        return self._plot_spectrum("magnitude_spectrum", x, "mag", "Magnitude (energy)", Fs, Fc, window, pad_to, sides, scale, **kwargs)

    def phase_spectrum(self, x, *, Fs=2.0, Fc=0.0, window=None, pad_to=None, sides="default", **kwargs):
        return self._plot_spectrum("phase_spectrum", x, "phase", "Phase (radians)", Fs, Fc, window, pad_to, sides, **kwargs)

    def angle_spectrum(self, x, *, Fs=2.0, Fc=0.0, window=None, pad_to=None, sides="default", **kwargs):
        return self._plot_spectrum("angle_spectrum", x, "angle", "Angle (radians)", Fs, Fc, window, pad_to, sides, **kwargs)

    def _ft_helper(self, x, NFFT=256, Fs=2.0, Fc=0.0, detrend=None, window=None, noverlap=0, pad_to=None, sides="default", scale_by_freq=True, mode="psd", scale="default") -> tuple[_np.ndarray, _np.ndarray, float]:
        x = _np.asarray(x)
        sides = ("onesided" if _np.isrealobj(x) else "twosided") if sides == "default" else sides
        step, n_fft = NFFT - noverlap, pad_to or NFFT
        if step <= 0 or n_fft < NFFT:
            raise ValueError("Invalid noverlap or pad_to value")
        win = self._get_window(window, NFFT)
        num_segments = (len(x) - noverlap) // step
        if num_segments == 0:
            raise ValueError("Not enough data to compute spectrum")
        mode = "psd" if mode in (None, "default") else mode.lower()
        cols = []
        for i in range(num_segments):
            seg = self._apply_detrend(x[i * step : i * step + NFFT], detrend)
            X, _ = self._fft_core(seg * win, n_fft, sides, Fs)
            if mode in ("psd", "spectrum", "magnitude"):
                is_p = mode in ("psd", "spectrum")
                sf = ((Fs if mode == "psd" and scale_by_freq else 1.0) * (_np.abs(win) ** 2).sum()) if is_p else _np.abs(win).sum()
                val = ((_np.abs(X) ** 2) if is_p else _np.abs(X)) / sf
                if sides == "onesided":
                    val[1 : None if n_fft % 2 else -1] *= 2.0
            elif mode in ("angle", "phase"):
                val = _np.angle(X)
            else:
                raise ValueError(f"Unknown mode: {mode}")
            cols.append(val)
        Pxx_matrix = _np.column_stack(cols)
        if mode == "phase":
            Pxx_matrix = _np.unwrap(Pxx_matrix, axis=0)
        scale = ("dB" if mode in ("psd", "spectrum") else "linear") if scale in (None, "default") else scale.lower()
        if scale == "dB":
            mult = 20.0 if mode == "magnitude" else 10.0
            Pxx_matrix = mult * _np.log10(_np.maximum(Pxx_matrix, 1e-20))
        _, freqs = self._fft_core(win, n_fft, sides, Fs)
        return Pxx_matrix, freqs + Fc, step

    def _csd_helper(self, x, y, NFFT=256, Fs=2.0, Fc=0.0, detrend=None, window=None, noverlap=0, pad_to=None, sides="default", scale_by_freq=True):
        x, y = _np.asarray(x), _np.asarray(y)
        if len(x) != len(y):
            raise ValueError("x and y vectors must have equal length")
        sides = ("onesided" if (_np.isrealobj(x) and _np.isrealobj(y)) else "twosided") if sides == "default" else sides
        step, n_fft = NFFT - noverlap, pad_to or NFFT
        if step <= 0 or n_fft < NFFT:
            raise ValueError("Invalid noverlap or pad_to value")
        win = self._get_window(window, NFFT)
        num_segments = (len(x) - noverlap) // step
        if num_segments == 0:
            raise ValueError("Not enough data to compute spectrum")
        Pxy = _np.zeros(n_fft if sides != "onesided" else (n_fft // 2 + 1), dtype=_np.complex128)
        Pxx = _np.zeros_like(Pxy, dtype=_np.float64)
        Pyy = _np.zeros_like(Pxy, dtype=_np.float64)
        for i in range(num_segments):
            seg_x = self._apply_detrend(x[i * step : i * step + NFFT], detrend)
            seg_y = self._apply_detrend(y[i * step : i * step + NFFT], detrend)
            X, _ = self._fft_core(seg_x * win, n_fft, sides, Fs)
            Y, _ = self._fft_core(seg_y * win, n_fft, sides, Fs)
            Pxy += X * _np.conj(Y)
            Pxx += _np.abs(X) ** 2
            Pyy += _np.abs(Y) ** 2
        Pxy /= num_segments
        Pxx /= num_segments
        Pyy /= num_segments
        sf = (Fs if scale_by_freq else 1.0) * (_np.abs(win) ** 2).sum()
        Pxy /= sf
        Pxx /= sf
        Pyy /= sf
        if sides == "onesided":
            sl = slice(1, None if n_fft % 2 else -1)
            Pxy[sl] *= 2.0
            Pxx[sl] *= 2.0
            Pyy[sl] *= 2.0
        _, freqs = self._fft_core(win, n_fft, sides, Fs)
        return Pxy, Pxx, Pyy, freqs + Fc

    def specgram(self, x, *, NFFT=256, Fs=2.0, Fc=0.0, detrend=None, window=None, noverlap=0, pad_to=None, sides="default", scale_by_freq=True, mode="psd", scale="default", cmap="viridis", **kwargs):
        Pxx, freqs, step = self._ft_helper(x, NFFT=NFFT, Fs=Fs, Fc=Fc, detrend=detrend, window=window, noverlap=noverlap, pad_to=pad_to, sides=sides, scale_by_freq=scale_by_freq, mode=mode, scale=scale)
        t = (_np.arange(Pxx.shape[1]) * step + (NFFT / 2.0)) / Fs
        if not isinstance(self, Axes):
            raise Warning("specgram is only supported on primary axes.")
        extent = [t[0], t[-1], freqs[0], freqs[-1]] if len(t) > 1 else None
        return Pxx, freqs, t, self.imshow(Pxx, cmap=cmap, origin="lower", aspect="auto", extent=extent, **kwargs)

    def psd(self, x, *, NFFT=256, Fs=2.0, Fc=0.0, detrend=None, window=None, noverlap=0, pad_to=None, sides="default", scale_by_freq=True, **kwargs):
        kws = {"alpha", "color", "c", "linestyle", "ls", "linewidth", "lw", "marker", "markersize", "ms", "label"}
        kwargs = self._check_kwargs("psd", kws, **kwargs)
        Pxx, freqs, _ = self._ft_helper(x, NFFT=NFFT, Fs=Fs, Fc=Fc, detrend=detrend, window=window, noverlap=noverlap, pad_to=pad_to, sides=sides, scale_by_freq=scale_by_freq, mode="psd", scale="linear")
        self.set_ylabel("Power Spectral Density (dB/Hz)")
        if isinstance(self, Axes):
            self.set_xlabel("Frequency (Hz)")
        return Pxx, freqs, self.plot(freqs, 10 * _np.log10(_np.mean(Pxx, axis=1)), **kwargs)

    def acorr(self, x, *, normed=True, usevlines=True, maxlags=None, **kwargs):
        kws = {"alpha", "color", "c", "linestyle", "ls", "linewidth", "lw", "marker", "markersize", "ms", "label"}
        kwargs = self._check_kwargs("acorr", kws, **kwargs)
        return self.xcorr(x, x, normed=normed, usevlines=usevlines, maxlags=maxlags, **kwargs)

    def csd(self, x, y, *, NFFT=256, Fs=2.0, Fc=0.0, detrend=None, window=None, noverlap=0, pad_to=None, sides="default", scale_by_freq=True, **kwargs):
        kws = {"alpha", "color", "c", "linestyle", "ls", "linewidth", "lw", "marker", "markersize", "ms", "label"}
        kwargs = self._check_kwargs("csd", kws, **kwargs)
        Pxy, _, _, freqs = self._csd_helper(x, y, NFFT=NFFT, Fs=Fs, Fc=Fc, detrend=detrend, window=window, noverlap=noverlap, pad_to=pad_to, sides=sides, scale_by_freq=scale_by_freq)
        csd_dB = 10.0 * _np.log10(_np.maximum(_np.abs(Pxy), 1e-20))
        self.set_ylabel(f"Cross Spectral Density ({"dB/Hz" if scale_by_freq else "dB"})")
        if isinstance(self, Axes):
            self.set_xlabel("Frequency (Hz)")
        return Pxy, freqs, self.plot(freqs, csd_dB, **kwargs)

    def cohere(self, x, y, *, NFFT=256, Fs=2.0, Fc=0.0, detrend=None, window=None, noverlap=0, pad_to=None, sides="default", scale_by_freq=True, **kwargs):
        kws = {"alpha", "color", "c", "linestyle", "ls", "linewidth", "lw", "marker", "markersize", "ms", "label"}
        kwargs = self._check_kwargs("cohere", kws, **kwargs)
        Pxy, Pxx, Pyy, freqs = self._csd_helper(x, y, NFFT=NFFT, Fs=Fs, Fc=Fc, detrend=detrend, window=window, noverlap=noverlap, pad_to=pad_to, sides=sides, scale_by_freq=scale_by_freq)
        Cxy = (_np.abs(Pxy) ** 2) / (_np.real(Pxx) * _np.real(Pyy) + 1e-20)
        Cxy = _np.clip(Cxy, 0.0, 1.0)
        self.set_ylabel("Coherence")
        if isinstance(self, Axes):
            self.set_xlabel("Frequency (Hz)")
        return Cxy, freqs, self.plot(freqs, Cxy, **kwargs)
    
    def xcorr(self, x, y, *, normed=True, usevlines=True, maxlags=None, **kwargs):
        kws = {"alpha", "color", "c", "linestyle", "ls", "linewidth", "lw", "marker", "markersize", "ms", "label"}
        kwargs = self._check_kwargs("xcorr", kws, **kwargs)
        x, y = _np.asarray(x), _np.asarray(y)
        Nx = len(x)
        if len(y) != Nx:
            raise ValueError("x and y must have the same length.")
        c = _np.correlate(x, y, mode="full")
        lags = _np.arange(-Nx + 1, Nx, dtype=_np.int64)
        if maxlags is not None:
            if maxlags >= Nx:
                raise ValueError(f"maxlags must be less than len(x) ({Nx})")
            mid = Nx - 1
            sl = slice(mid - maxlags, mid + maxlags + 1)
            c, lags = c[sl], lags[sl]
        if normed:
            c = c / _np.sqrt(_np.dot(x, x) * _np.dot(y, y))
        axl = None
        if usevlines:
            res = self.vlines(lags, [0], c, **kwargs) if hasattr(self, "vlines") else self.plot(lags, c, **kwargs)
            if isinstance(self, Axes):
                axl = self.axhline(0, color=kwargs.get("color", "black"), lw=0.5)
            elif isinstance(self, Secondary):
                axl = self._primary.axhline(0, color=kwargs.get("color", "black"), lw=0.5)
        else:
            res = self.plot(lags, c, **kwargs)
        return lags, c, res, axl
    
    def pie(self, x, *, explode=None, labels=None, colors=None, autopct=None, pctdistance=0.6, labeldistance=1.1, radius=1, startangle=0, counterclock=True, wedgeprops=None, rotate_labels=False, normalize=True, center_text=None):
        kws = {"width"}
        kwargs = self._check_kwargs("pie: wedgeprops", kws, **wedgeprops) if wedgeprops else {}
        assert self._fig is not None
        self._fig._add_required_package("\\usepackage{wheelchart}")
        if center_text is not None:
            ct = center_text #tex_text(center_text)
        else:
            ct = None
        e = Pie(self, x, explode=explode, labels=labels, colors=colors, autopct=autopct, pctdistance=pctdistance, labeldistance=labeldistance, radius=radius, startangle=startangle, counterclock=counterclock, wedgeprops=kwargs, rotate_labels=rotate_labels, normalize=normalize, at=self._axis_options.get("alias", self._axis_options.get("name", None)), center_text=ct)
        self._externs = True
        self._fig._add_external(e)
        return e

    def pie_label(self, container, labels, *, distance=0.6, rotate=False):
        container._add_labels(labels, distance=distance, rotate=rotate)

    def eventplot(self, positions, *, orientation="horizontal", lineoffsets=1, linelengths=1, linewidths=None, colors=None, alpha=None, linestyles="solid", **kwargs):
        kws = {"color", "c", "linestyle", "ls", "linewidth", "lw", "label"}
        kwargs = self._check_kwargs("eventplot", kws, **kwargs)
        positions = _np.asarray(positions)
        if positions.ndim == 1:
            positions = positions[None, :]
            n = 1
        else:
            n = positions.shape[0]
        if colors is not None:
            try:
                c = [self._match_color(colors) for _ in range(n)]
                colors = [colors for _ in range(n)]
            except:
                if len(colors) != n:
                    raise Warning(f"Length of colors ({len(colors)}) does not match number of datasets ({n}).")
                colors = [colors[i] for i in range(n)]
        else:
            colors = [None for _ in range(n)]
        def _apply_to_n(prop) -> list:
            if prop is None:
                return [None for _ in range(n)]
            if isinstance(prop, (int, float, str)):
                return [prop for _ in range(n)]
            elif len(prop) != n:
                raise Warning(f"Length of property ({len(prop)}) does not match number of datasets ({n}).")
            return prop
        if lineoffsets is None:
            lineoffsets = [0 for _ in range(n)]
        elif isinstance(lineoffsets, (int, float)):
            lineoffsets = [lineoffsets*i for i in range(n)]
        else:
            lineoffsets = _apply_to_n(lineoffsets)
        linelengths = _apply_to_n(linelengths)
        linewidths = _apply_to_n(linewidths)
        alpha = _apply_to_n(alpha)
        linestyles = _apply_to_n(linestyles)
        labels = _apply_to_n(kwargs.pop("label", None))
        output = []
        for i in range(n):
            kws = kwargs.copy()
            pos = positions[i]
            loc = (lineoffsets[i]) - (linelengths[i] / 2 if linelengths[i] is not None else 0.5) if lineoffsets is not None else 0
            loc = loc * _np.ones_like(pos)
            if alpha[i] is not None:
                kws["opacity"] = alpha[i]
            if colors[i] is not None:
                kws["c"] = colors[i]
            if linewidths[i] is not None:
                kws["lw"] = linewidths[i]
            if linestyles[i] is not None:
                kws["ls"] = linestyles[i]
            q = Single(self, None, {}, None, **kws)._style_string()
            st = {"draw": "none", "mark": "none"}
            if labels[i] is not None:
                st["legend image code/.code"] = f"{{\\draw[{q}] (0cm,0cm) -- (0.6cm,0cm);}}"
            st["error bars/.cd"] = "none"
            if orientation == "horizontal":
                st["y dir"] = "plus"
                st["y fixed"] = linelengths[i]
                pts = (pos, loc)
            else: # vertical
                st["x dir"] = "plus"
                st["x fixed"] = linelengths[i]
                pts = (loc, pos)
            st["error bar style"] = f"{{{q}}}"
            st["error mark"] = "none"
            e = Graph(self, pts, settings=st, color=True, label=labels[i])
            self._elements[self._get_overlay()].append(e)
            output.append(e)
        return output

    def axvline(self, x, ymin=0, ymax=1, **kwargs):
        kws = {"fmt", "base", "alpha", "color", "c", "linestyle", "ls", "linewidth", "lw", "label"}
        kwargs = self._check_kwargs("axvline", kws, **kwargs)
        self._ext_ymin = self._ext_ymax = True
        return self._plot(x, (ymin, ymax), settings={"axvline": None}, **kwargs)

    def axhline(self, y, xmin=0, xmax=1, **kwargs):
        kws = {"fmt", "base", "alpha", "color", "c", "linestyle", "ls", "linewidth", "lw", "label"}
        kwargs = self._check_kwargs("axhline", kws, **kwargs)
        if isinstance(self, Secondary):
            self._primary._ext_xmin = self._primary._ext_xmax = True
        else:
            self._ext_xmin = self._ext_xmax = True
        return self._plot((xmin, xmax), y, settings={"axhline": None}, **kwargs)

    def axvspan(self, xmin, xmax, ymin=0, ymax=1, **kwargs):
        kws = {"c", "color", "alpha", "label", "hatch", "hatch_color", "hatch_linewidth", "hatch_distance"}
        kwargs = self._check_kwargs("axvspan", kws, **kwargs)
        self._ext_xmin = self._ext_xmax = True
        self._ext_ymin = self._ext_ymax = True
        if TikzConfig.USE_GROUPPLOTS:
            self._axis_args.add("set layers")
        return self._plot([xmin, xmax], [ymin, ymax], settings={"axvspan": None}, **kwargs)

    def axhspan(self, ymin, ymax, xmin=0, xmax=1, **kwargs):
        kws = {"c", "color", "alpha", "label", "hatch", "hatch_color", "hatch_linewidth", "hatch_distance"}
        kwargs = self._check_kwargs("axhspan", kws, **kwargs)
        if isinstance(self, Secondary):
            self._primary._ext_xmin = self._primary._ext_xmax = True
        else:
            self._ext_xmin = self._ext_xmax = True
        self._ext_ymin = self._ext_ymax = True
        if TikzConfig.USE_GROUPPLOTS:
            self._axis_args.add("set layers")
        return self._plot([xmin, xmax], [ymin, ymax], settings={"axhspan": None}, **kwargs)

    def set_ylabel(self, label, **kwargs):
        self._not_hidable()
        kws = {"fontsize", "color", "c", "loc", "rotation"}
        kwargs = self._check_kwargs("set_ylabel", kws, **kwargs)
        st = {}
        if "fontsize" in kwargs:
            st["font"] = self._tex_fontsize(kwargs["fontsize"])
        if "color" in kwargs or "c" in kwargs:
            c = kwargs.get("color", kwargs.get("c", None))
            st["text"] = self._match_color(c)
        if "loc" in kwargs:
            loc = kwargs["loc"]
            if loc not in ["top", "center", "bottom"]:
                raise Warning(f"Invalid loc: {loc}. Must be one of 'top', 'center', or 'bottom'.")
            if loc == "top":
                st["at"] = "{(yticklabel cs:1)}"
                if isinstance(self, Secondary):
                    st["anchor"] = "south west"
                else:
                    st["anchor"] = "south east"
            elif loc == "bottom":
                st["at"] = "{(yticklabel cs:0)}"
                if isinstance(self, Secondary):
                    st["anchor"] = "south west"
                else:
                    st["anchor"] = "south east"
            else:
                st["at"] = {}
                st["anchor"] = {}
        if "rotation" in kwargs:
            if isinstance(kwargs["rotation"], (int, float)):
                st["rotate"] = str(kwargs["rotation"])
            elif isinstance(kwargs["rotation"], str):
                if kwargs["rotation"] not in ["vertical", "horizontal"]:
                    raise Warning(f"Invalid rotation: {kwargs['rotation']}. Must be one of 'vertical' or 'horizontal'.")
                if kwargs["rotation"] == "horizontal":
                    if isinstance(self, Secondary):
                        st["rotate"] = "-90"
                    else:
                        st["rotate"] = "-90"
                else:
                    st["rotate"] = "-90"
            else:
                st["rotate"] = {}
        if "\n" in label:
            label = label.replace("\n", r"\\")
            st["align"] = "center"
        if st:
            self._update_axis_options("y label style", st)
        self._axis_options["ylabel"] = f"{{{tex_text(label)}}}"

    def set_ylim(self, *args, **kwargs):
        bottom = None
        top = None
        for k in kwargs:
            if k not in ["bottom", "top"]:
                print(f"Invalid argument {kwargs.pop(k)} in ylim")

        if len(args) == 1:
            bottom, top = args[0]
        elif len(args) == 2:
            bottom, top = args
        elif len(args) > 2:
            raise ValueError("set_ylim accepts at most 2 positional arguments")

        if "bottom" in kwargs:
            bottom = kwargs["bottom"]
        if "top" in kwargs:
            top = kwargs["top"]

        if bottom is not None:
            self._axis_options["ymin"] = bottom
        if top is not None:
            self._axis_options["ymax"] = top

    def set_yscale(self, *args, **kwargs):
        kws = {"base"}
        kwargs = self._check_kwargs("set_yscale", kws, **kwargs)
        if "log" in args:
            self._axis_options["ymode"] = "log"
        if "base" in kwargs:
            self._axis_options["log basis y"] = kwargs["base"]

    def set_yticks(self, *ticks, labels=None, scaled=None, **kwargs):
        pass_to_labels = {"rotation", "va", "verticalalignment", "ha", "horizontalalignment"}
        kws = {"color", "c", "fontsize"} | pass_to_labels
        kwargs = self._check_kwargs("set_yticks", kws, **kwargs)
        st = {}
        if scaled is not None:
            self._axis_options["scaled y ticks"] = "true" if scaled else "false"
        if "color" in kwargs or "c" in kwargs:
            c = kwargs.get("color", kwargs.get("c", None))
            st["text"] = self._match_color(c)
        if "fontsize" in kwargs:
            st["font"] = self._tex_fontsize(kwargs["fontsize"])
        if st:
            self._update_axis_options("y tick label style", st)
        passing = {k: kwargs[k] for k in pass_to_labels if k in kwargs}
        if passing:
            self.set_yticklabels(**passing)
        if ticks:
            if len(ticks) == 2:
                ticks, labels = ticks
            elif len(ticks) == 1 and isinstance(ticks[0], Iterable):
                ticks = list(ticks[0])
            else: raise Warning("Too many positional arguments for set_xticks. Expected 1 or 2.")
            if list(ticks) != []:
                s_ticks = map(str, ticks)
                self._axis_options["ytick"]=f"{{{','.join(s_ticks)}}}"
                if labels is not None and len(labels)==len(ticks):
                    self._axis_options["yticklabels"]=f"{{{tex_text(','.join(labels))}}}"
                elif labels is not None and len(labels) == 0:
                    self._axis_options["yticklabels"]=r"{}"
                    self._yticks = False
            else:
                self._axis_options["ytick"]=r"\empty"
                self._yticks = False

    def set_yticklabels(self, *labels, **kwargs):
        kws = {"color", "c", "fontsize", "rotation", "ha", "horizontalalignment", "va", "verticalalignment"}
        kwargs = self._check_kwargs("set_yticklabels", kws, **kwargs)
        st = {}
        if "color" in kwargs or "c" in kwargs:
            c = kwargs.get("color", kwargs.get("c", None))
            st["text"] = self._match_color(c)
        if "fontsize" in kwargs:
            st["font"] = self._tex_fontsize(kwargs["fontsize"])
        if "rotation" in kwargs:
            st["rotate"] = kwargs["rotation"]
        if "va" in kwargs or "verticalalignment" in kwargs:
            va = kwargs.get("va", kwargs.get("verticalalignment", None))
            current = self._axis_options.get("y tick label style", {}).get("anchor", None)
            if current is not None:
                current = current.replace("north", "").replace("south", "")
            if va == "top":
                st["anchor"] = "north" + (f" {current}" if current else "")
            elif va == "bottom":
                st["anchor"] = "south" + (f" {current}" if current else "")
            elif va != "center":
                raise Warning(f"Invalid verticalalignment: {va}. Must be one of 'top', 'bottom', or 'center'.")
        if "ha" in kwargs or "horizontalalignment" in kwargs:
            ha = kwargs.get("ha", kwargs.get("horizontalalignment", None))
            if "anchor" in st:
                current = st["anchor"]
            else:
                current = self._axis_options.get("y tick label style", {}).get("anchor", None)
            if current is not None:
                current = current.replace("east", "").replace("west", "")
            if ha == "left":
                st["anchor"] = (f"{current}" if current else "") + "west"
            elif ha == "right":
                st["anchor"] = (f"{current}" if current else "") + "east"
            elif ha != "center":
                raise Warning(f"Invalid horizontalalignment: {ha}. Must be one of 'left', 'right', or 'center'.")
        if st:
            self._update_axis_options("y tick label style", st)
        if list(labels) != []:
            if len(labels) == 1 and isinstance(labels[0], (list, tuple)):
                if len(labels[0]) > 0:
                    self._axis_options["yticklabels"]=f"{{{tex_text(','.join(labels[0]))}}}"
                else:
                    self._axis_options["yticklabels"]=r"{}"
                    self._axis_options["scaled y ticks"]="false"
                    self._yticks = False

    def set_xlabel(self, label, **kwargs):
        if isinstance(self, Secondary):
            return self._primary.set_xlabel(label, **kwargs)
        self._not_hidable()
        kws = {"fontsize", "color", "c", "loc", "rotation"}
        kwargs = self._check_kwargs("set_xlabel", kws, **kwargs)
        st = {}
        if "fontsize" in kwargs:
            st["font"] = self._tex_fontsize(kwargs["fontsize"])
        if "color" in kwargs or "c" in kwargs:
            c = kwargs.get("color", kwargs.get("c", None))
            st["text"] = self._match_color(c)
        if "loc" in kwargs:
            loc = kwargs["loc"]
            if loc not in ["left", "center", "right"]:
                raise Warning(f"Invalid loc: {loc}. Must be one of 'left', 'center', or 'right'.")
            if loc == "left":
                st["at"] = "{(xticklabel cs:0)}"
                st["anchor"] = "north west"
            elif loc == "right":
                st["at"] = "{(xticklabel cs:1)}"
                st["anchor"] = "north east"
            else:
                st["at"] = {}
                st["anchor"] = {}
        if "rotation" in kwargs:
            if isinstance(kwargs["rotation"], (int, float)):
                st["rotate"] = str(kwargs["rotation"])
            elif isinstance(kwargs["rotation"], str):
                if kwargs["rotation"] not in ["vertical", "horizontal"]:
                    raise Warning(f"Invalid rotation: {kwargs['rotation']}. Must be one of 'vertical' or 'horizontal'.")
                if kwargs["rotation"] == "vertical":
                    st["rotate"] = "-90"
            else:
                st["rotate"] = {}
        if "\n" in label:
            label = label.replace("\n", r"\\")
            st["align"] = "center"
        if st:
            self._update_axis_options("x label style", st)
        self._axis_options["xlabel"] = f"{{{tex_text(label)}}}"

    def set_title(self, title, **kwargs):
        if isinstance(self, Secondary):
            return self._primary.set_title(title, **kwargs)
        self._not_hidable()
        kws = {"fontsize", "color", "c", "loc", "y", "pad"}
        kwargs = self._check_kwargs("set_title", kws, **kwargs)
        st = {}
        if "fontsize" in kwargs:
            st["font"] = self._tex_fontsize(kwargs["fontsize"])
        if "color" in kwargs or "c" in kwargs:
            c = kwargs.get("color", kwargs.get("c", None))
            st["text"] = self._match_color(c)
        if "pad" in kwargs:
            if isinstance(kwargs["pad"], (int, float)):
                st["yshift"] = str(kwargs["pad"]-6) + "pt"
            else:
                raise Warning(f"Invalid pad: {kwargs['pad']}. Must be a number.")
        yloc = kwargs.get("y", 1.0)
        if "loc" in kwargs:
            loc = kwargs["loc"]
            if loc not in ["left", "center", "right"]:
                raise Warning(f"Invalid loc: {loc}. Must be one of 'left', 'center', or 'right'.")
            if loc == "left":
                st["at"] = f"{{(0.0,{yloc})}}"
                st["anchor"] = "south west"
            elif loc == "right":
                st["at"] = f"{{(1.0,{yloc})}}"
                st["anchor"] = "south east"
            else:
                st["at"] = {}
                if yloc is None:
                    st["anchor"] = {}
                else:
                    st["anchor"] = "south"
                    st["at"] = f"{{(0.5,{yloc})}}"
        else:
            st["anchor"] = "south"
            st["at"] = f"{{(0.5,{yloc})}}"
        if "\n" in title:
            title = title.replace("\n", r"\\")
            st["align"] = "center"
        if st:
            self._update_axis_options("title style", st)
        self._axis_options["title"] = f"{{{tex_text(title)}}}"

    def grid(self, visible=True, which="major", **kwargs):
        if isinstance(self, Secondary):
            return self._primary.grid(visible=visible, which=which, **kwargs)
        self._not_hidable()
        if not visible:
            self._axis_options["grid"] = "none"
            return
        selector = which + " "
        if which == "major":
            if "grid" in self._axis_options and self._axis_options["grid"] == "minor":
                self._axis_options["grid"] = "both"
            else:
                self._axis_options["grid"] = "major"

        elif which == "minor":
            if "grid" in self._axis_options and self._axis_options["grid"] == "major":
                self._axis_options["grid"] = "both"
            else:
                self._axis_options["grid"] = "minor"

        elif which == "both":
            self._axis_options["grid"] = "both"
            selector = ""
        
        if kwargs:
            accepted_kwargs = {"color", "c", "linestyle", "ls", "linewidth", "lw", "alpha"}
            kwargs = self._check_kwargs("grid", accepted_kwargs, **kwargs)
            g = Graph(self, None, {}, None, None, **kwargs)._style_string()
            self._axis_options[f"{selector}grid style"] = f"{{{g}}}"
            
    def set_minorticks_num(self, num):
        if isinstance(self, Secondary):
            return self._primary.set_minorticks_num(num)
        self._axis_options["minor tick num"] = num

    def set_xlim(self, *args, **kwargs):
        if isinstance(self, Secondary):
            return self._primary.set_xlim(*args, **kwargs)
        left = None
        right = None
        for k in kwargs:
            if k not in ["left", "right"]:
                print(f"Invalid argument {kwargs.pop(k)} in ylim")

        if len(args) == 1:
            left, right = args[0]
        elif len(args) == 2:
            left, right = args
        elif len(args) > 2:
            raise ValueError("set_xlim accepts at most 2 positional arguments")

        if "left" in kwargs:
            left = kwargs["left"]
        if "right" in kwargs:
            right = kwargs["right"]

        if left is not None:
            self._axis_options["xmin"] = left
        if right is not None:
            self._axis_options["xmax"] = right

    def set_xscale(self, *args, **kwargs):
        if isinstance(self, Secondary):
            return self._primary.set_xscale(*args, **kwargs)
        kws = {"base"}
        kwargs = self._check_kwargs("set_xscale", kws, **kwargs)
        if "log" in args:
            self._axis_options["xmode"] = "log"
        if "base" in kwargs:
            self._axis_options["log basis x"] = kwargs["base"]

    def set_xticks(self, *ticks, labels=None, scaled=None, **kwargs):
        if isinstance(self, Secondary):
            return self._primary.set_xticks(*ticks, labels=labels, **kwargs)
        pass_to_labels = {"rotation", "ha", "horizontalalignment", "va", "verticalalignment"}
        kws = {"color", "c", "fontsize"} | pass_to_labels
        kwargs = self._check_kwargs("set_xticks", kws, **kwargs)
        if scaled is not None:
            self._axis_options["scaled x ticks"] = "true" if scaled else "false"
        st = {}
        if "color" in kwargs or "c" in kwargs:
            c = kwargs.get("color", kwargs.get("c", None))
            st["text"] = self._match_color(c)
        if "fontsize" in kwargs:
            st["font"] = self._tex_fontsize(kwargs["fontsize"])
        if st:
            self._update_axis_options("x tick style", st)
        passing = {k: kwargs[k] for k in pass_to_labels if k in kwargs}
        if passing:
            self.set_xticklabels(**passing)
        if ticks:
            if len(ticks) == 2:
                ticks, labels = ticks
            elif len(ticks) == 1 and isinstance(ticks[0], Iterable):
                ticks = list(ticks[0])
            else: raise Warning("Too many positional arguments for set_xticks. Expected 1 or 2.")
            if list(ticks) != []:
                s_ticks = map(str, ticks)
                self._axis_options["xtick"]=f"{{{','.join(s_ticks)}}}"
                if labels is not None and len(labels)==len(ticks):
                    self._axis_options["xticklabels"]=f"{{{tex_text(','.join(labels))}}}"
                elif labels is not None and len(labels) == 0:
                    self._axis_options["xticklabels"]=r"{}"
                    self._xticks = False
            else:
                self._axis_options["xtick"]=r"\empty"
                self._xticks = False

    def set_xticklabels(self, *labels, **kwargs):
        if isinstance(self, Secondary):
            return self._primary.set_xticklabels(*labels, **kwargs)
        kws = {"color", "c", "fontsize", "rotation", "ha", "horizontalalignment", "va", "verticalalignment"}
        kwargs = self._check_kwargs("set_xticklabels", kws, **kwargs)
        st = {}
        if "color" in kwargs or "c" in kwargs:
            c = kwargs.get("color", kwargs.get("c", None))
            st["text"] = self._match_color(c)
        if "fontsize" in kwargs:
            st["font"] = self._tex_fontsize(kwargs["fontsize"])
        if "rotation" in kwargs:
            st["rotate"] = kwargs["rotation"]
        if "ha" in kwargs or "horizontalalignment" in kwargs:
            ha = kwargs.get("ha", kwargs.get("horizontalalignment", None))
            current = self._axis_options.get("x tick label style", {}).get("anchor", None)
            if current is not None:
                current = current.replace("east", "").replace("west", "")
            if ha == "left":
                st["anchor"] = (f"{current} " if current else "") + "west"
            elif ha == "right":
                st["anchor"] = (f"{current} " if current else "") + "east"
            elif ha != "center":
                raise Warning(f"Invalid horizontalalignment: {ha}. Must be one of 'left', 'center', or 'right'.")
        if "va" in kwargs or "verticalalignment" in kwargs:
            va = kwargs.get("va", kwargs.get("verticalalignment", None))
            if "anchor" in st:
                current = st["anchor"]
            else:
                current = self._axis_options.get("x tick label style", {}).get("anchor", None)
            if current is not None:
                current = current.replace("north", "").replace("south", "")
            if va == "top":
                st["anchor"] = "north" + (f" {current}" if current else "")
            elif va == "bottom":
                st["anchor"] = "south" + (f" {current}" if current else "")
            elif va != "center":
                raise Warning(f"Invalid verticalalignment: {va}. Must be one of 'top', 'center', or 'bottom'.")
        if st:
            self._update_axis_options("x tick label style", st)
        if list(labels) != []:
            if len(labels) == 1 and isinstance(labels[0], (list, tuple)):
                if len(labels[0]) > 0:
                    self._axis_options["xticklabels"]=f"{{{tex_text(','.join(labels[0]))}}}"
                else:
                    self._axis_options["xticklabels"]=r"{}"
                    self._axis_options["scaled x ticks"]="false"
                    self._xticks = False

    def tick_params(self, axis="both", **kwargs):
        kws = {"color", "c", "labelsize", "labelcolor", "colors", "direction", "top", "bottom", "left", "right", "labelbottom", "labelleft"}
        kwargs = self._check_kwargs("tick_params", kws, **kwargs)
        if axis not in ["x", "y", "both"]:
            raise Warning(f"Invalid axis: {axis}. Must be one of 'x', 'y', or 'both'.")
        if isinstance(self, Secondary):
            if axis != "y":
                raise Warning("tick_params only supports axis='y' for secondary axes.")
        X_POS_MAP = {"top": (True, False), "bottom": (False, True), "both": (True, True), "none": (False, False)}
        Y_POS_MAP = {"left": (True, False), "right": (False, True), "both": (True, True), "none": (False, False)}
        xt_b, xt_t = X_POS_MAP.get(kwargs.pop("xtick pos", "both"), (True, True))
        yt_l, yt_r = Y_POS_MAP.get(kwargs.pop("ytick pos", "both"), (True, True))
        prefix = "x" if axis == "x" else ("y" if axis == "y" else "")
        if "bottom" in kwargs:
            if axis == "y":
                raise Warning("Cannot set 'bottom' for y-axis.")
            xt_b = kwargs.pop("bottom")
        if "top" in kwargs:
            if axis == "y":
                raise Warning("Cannot set 'top' for y-axis.")
            xt_t = kwargs.pop("top")
        if "left" in kwargs:
            if axis == "x":
                raise Warning("Cannot set 'left' for x-axis.")
            yt_l = kwargs.pop("left")
        if "right" in kwargs:
            if axis == "x":
                raise Warning("Cannot set 'right' for x-axis.")
            yt_r = kwargs.pop("right")
        if kwargs.get("labelbottom", True) == False:
            if axis == "y":
                raise Warning("Cannot set 'labelbottom' for y-axis.")
            self._axis_options["xticklabels"] = r"\empty"
        if kwargs.get("labelleft", True) == False:
            if axis == "x":
                raise Warning("Cannot set 'labelleft' for x-axis.")
            self._axis_options["yticklabels"] = r"\empty"
        X_INV = {v: k for k, v in X_POS_MAP.items()}
        Y_INV = {v: k for k, v in Y_POS_MAP.items()}
        self._axis_options["xtick pos"] = X_INV[(xt_t, xt_b)]
        self._axis_options["ytick pos"] = Y_INV[(yt_l, yt_r)]
        if "colors" in kwargs:
            c = self._match_color(kwargs.pop("colors"))
            self._update_axis_options(prefix + " tick style", {"draw": c})
            self._update_axis_options(prefix + " tick label style", {"text": c})
        if "color" in kwargs or "c" in kwargs:
            c = self._match_color(kwargs.get("color", kwargs.get("c")))
            self._update_axis_options(prefix + " tick style", {"draw": c})
        if "labelcolor" in kwargs:
            c = self._match_color(kwargs["labelcolor"])
            self._update_axis_options(prefix + " tick label style", {"text": c})
        if "labelsize" in kwargs:
            fs = kwargs["labelsize"]
            self._update_axis_options(prefix + " tick label style", {"font": self._tex_fontsize(fs)})
        if "direction" in kwargs:
            direction = kwargs["direction"]
            if direction not in ["in", "out", "inout"]:
                raise Warning(f"Invalid direction: {direction}. Must be one of 'in', 'out', or 'inout'.")
            TICK_DIR_MAP = {"in": "inside", "out": "outside", "inout": "center"}
            self._update_axis_options(prefix + "tick align", TICK_DIR_MAP[direction])
        if self._axis_options["xtick pos"] == "both":
            self._axis_options.pop("xtick pos")
        elif self._axis_options["xtick pos"] == "none":
            self._update_axis_options("xtick style", {"draw": self._axis_options.pop("xtick pos")})
        if self._axis_options["ytick pos"] == "both":
            self._axis_options.pop("ytick pos")
        elif self._axis_options["ytick pos"] == "none":
            self._update_axis_options("ytick style", {"draw": self._axis_options.pop("ytick pos")})

    _LEGEND_LOC_MAP = ["best", "upper right", "upper left", "lower left", "lower right", "right", "center left", "center right", "lower center", "upper center", "center"]
    _ANCHOR_MAP = {"top": "north", "bottom": "south", "upper": "north", "lower": "south", "left": "west", "right": "east", "center": "center"}
    _FONT_SIZE_MAP = {"xx-small": "tiny", "x-small": "scriptsize", "small": "footnotesize", "medium": "small", "large": "normalsize", "x-large": "large", "xx-large": "Large"}

    def _tex_fontsize(self, fs):
        if isinstance(fs, str):
            if fs in ["xx-small", "x-small", "small", "medium", "large", "x-large", "xx-large"]:
                return f"\\{self._FONT_SIZE_MAP[fs]}"
            else:
                raise Warning(f"Invalid fontsize: {fs}. Must be one of 'xx-small', 'x-small', 'small', 'medium', 'large', 'x-large', or 'xx-large'.")
        elif isinstance(fs, int) and fs > 0:
            return f"\\fontsize{{{fs}}}{{{round(fs*1.2)}}}\\selectfont"
        else:
            raise Warning(f"Invalid fontsize: {fs}. Must be a string or a positive integer.")

    def _match_color(self, input):
        if isinstance(self, Axes) or isinstance(self, Secondary):
            if input == "none":
                return "none"
            ccode, op = _tex_color(input, self._style)
            if isinstance(ccode, str):
                return ccode
            r,g,b = ccode
            self._add_col(r,g,b)
            return f"c{r:.3f}{g:.3f}{b:.3f}".replace(".", "")

    def legend(self, *args, **kwargs):
        kws = {"loc", "anchor", "ncols", "facecolor", "edgecolor", "labelcolor", "frameon", "fontsize", "reverse"}
        kwargs = self._check_kwargs("legend", kws, **kwargs)
        legend_string = {}
        if "loc" in kwargs:
            loc = kwargs["loc"]
            lx = ly = posit = None
            if isinstance(loc, tuple):
                try:
                    lx,ly=float(loc[0]), float(loc[1])
                    posit = "south west"
                except: 
                    print(f"Error parsing legend location: {loc}")
            else:
                if isinstance(loc, int):
                    loc = self._LEGEND_LOC_MAP[loc]
                posit = " ".join([self._ANCHOR_MAP[k] for k in self._ANCHOR_MAP if k in str(loc)])
                if "center" in posit:
                    if "north" in posit or "south" in posit or "west" in posit or "east" in posit:
                        posit = posit.replace("center", "")
                lx, ly = 0.5, 0.5
                if "north" in posit:
                    ly = 1 - TikzConfig.LEGEND_REL_Y
                elif "south" in posit:
                    ly = TikzConfig.LEGEND_REL_Y
                if "west" in posit:
                    lx = TikzConfig.LEGEND_REL_X
                elif "east" in posit:
                    lx = 1 - TikzConfig.LEGEND_REL_X

            if lx is not None and ly is not None:
                legend_string["at"] = "{(" + f"{lx},{ly}" + r")}"
            if posit is not None and len(posit):
                legend_string["anchor"] = posit
        if "anchor" in kwargs:
            anchor = kwargs["anchor"]
            if anchor in ["north", "south", "east", "west", "center", "north west", "north east", "south west", "south east"]:
                legend_string["anchor"] = anchor
            else:
                print(f"Invalid anchor: {anchor}. Must be one of 'north', 'south', 'east', 'west', 'center', 'north west', 'north east', 'south west', or 'south east'.")

        if "facecolor" in kwargs and (isinstance(self, Axes) or isinstance(self, Secondary)):
            ccode = self._match_color(kwargs["facecolor"])
            if ccode is not None:
                legend_string["fill"] = ccode
        if "edgecolor" in kwargs and (isinstance(self, Axes) or isinstance(self, Secondary)):
            ccode = self._match_color(kwargs["edgecolor"])
            if ccode is not None:
                legend_string["draw"] = ccode
        if "labelcolor" in kwargs and (isinstance(self, Axes) or isinstance(self, Secondary)):
            ccode = self._match_color(kwargs["labelcolor"])
            if ccode is not None:
                self._legend_lab_col = ccode
        if "frameon" in kwargs and not kwargs["frameon"]:
            legend_string["draw"] = "none"                      
        if "legend style" in self._axis_options:
            self._axis_options["legend style"].update(legend_string)
        else:
            self._axis_options["legend style"] = legend_string
        if "fontsize" in kwargs:
            fs = kwargs["fontsize"]
            legend_string["font"] = self._tex_fontsize(fs)
        self._legend_on = True
        if "ncols" in kwargs:
            self._axis_options["legend columns"] = kwargs["ncols"]
        if "reverse" in kwargs and kwargs["reverse"]:
            self._axis_options["reverse legend"] = None
        if len(args) == 2:
            self._add_legend = list(args)
        elif len(args) == 1:
            labs = args[0]
            if len(labs) > len(self._elements):
                print("Legend: more labels than elements")
            else:
                all_elements = self._get_all_elements()
                for i in range(len(labs)):
                    all_elements[i]._set_label(tex_text(labs[i]))

    def bxp(self, bxpstats, positions=None, *, widths=None, orientation="vertical", showcaps=True, showbox=True, showfliers=True, showmeans=False, boxprops=None, whiskerprops=None, flierprops=None, medianprops=None, meanprops=None, capwidths=None, tex_settings = {}):
        req_keys = {"med": "median", "q1": "lower quartile", "q3": "upper quartile", "whislo": "lower whisker", "whishi": "upper whisker", "mean": "average", "fliers": None}
        if not (isinstance(bxpstats, list) and all(isinstance(d, dict) for d in bxpstats)):
            raise Warning("bxpstats must be a list of dictionaries.")
        if positions is None: positions = list(range(1, 1+len(bxpstats)))
        output = []
        if widths is not None and isinstance(widths, (int, float)): widths = [widths] * len(bxpstats)
        if capwidths is not None and isinstance(capwidths, (int, float)): capwidths = [capwidths] * len(bxpstats)
        for i in range(len(bxpstats)):
            d = bxpstats[i]
            if any(k not in req_keys for k in d):
                raise Warning(f"bxpstats allow only the following keys: {req_keys.keys()}.")
            opts = {}
            mark_opts = {}
            for k in d:
                if req_keys[k] is not None:
                    opts[req_keys[k]] = d[k]
            if orientation == "vertical":
                opts["draw direction"] = "y"
            if positions[i] != 0:
                opts["draw position"] = positions[i]
            def clear_mark_opts(dct):
                if "markerfacecolor" in dct: dct["facecolor"] = dct.pop("markerfacecolor")
                if "markeredgecolor" in dct: dct["color"] = dct.pop("markeredgecolor")
                return dct
            meanprops = clear_mark_opts(meanprops) if meanprops is not None and isinstance(meanprops, dict) else meanprops
            flierprops = clear_mark_opts(flierprops) if flierprops is not None and isinstance(flierprops, dict) else flierprops
            props_dict = {"every box/.style": boxprops, "every whisker/.style": whiskerprops, "every median/.style": medianprops, "every average/.style": meanprops}
            for k,v in props_dict.items():
                if v is not None and isinstance(v, dict):
                    q = Single(self, None, {}, None, **v)._style_string()
                    opts[k] = f"{{{q}}}"
            if flierprops is not None and isinstance(flierprops, dict):
                mark_opts = Graph(self, None, {}, None, None, **flierprops)._style_string()
            if widths is not None:
                opts["box extend"] = widths[i]
            if capwidths is not None:
                opts["whisker extend"] = capwidths[i]
            if not showcaps:
                opts.pop("whisker extend", None)
                opts["every whisker/.style"] = {"draw": "none"}
            if not showbox:
                opts["every box/.style"] = {"draw": "none"}
            if not showmeans:
                opts.pop("average", None)

            settings: dict[str, Any] = {"boxplot prepared": opts}
            if mark_opts != "":
                settings["every mark/.style"] = f"{{{mark_opts}}}"
            if showfliers and "fliers" in d and d["fliers"] is not None:
                e = Single(self, d["fliers"], settings=settings | tex_settings)
            else:
                e = Single(self, [], settings=settings | tex_settings)
            self._elements[self._get_overlay()].append(e)
            output.append(e)
        return output            

    def boxplot(self, x, *, sym=None, orientation="vertical", whis=1.5, positions=None, widths=0.5, usermedians=None, showmeans=False, showcaps=True, showbox=True, showfliers=True, boxprops=None, tick_labels=None, flierprops=None, medianprops=None, meanprops=None, whiskerprops=None, manage_ticks=True, capwidths=None, autorange=True):
        if isinstance(x, (list, tuple)) and len(x) > 0 and isinstance(x[0], (list, tuple, _np.ndarray)):
            try:
                datasets = [_np.asarray(ds, dtype=_np.float64) for ds in x]
                if any(ds.ndim != 1 for ds in datasets):
                    raise ValueError("Nested datasets must all be 1-dimensional.")
            except (ValueError, TypeError):
                x_arr = _np.asarray(x)
                if x_arr.ndim == 2:
                    datasets = [col for col in x_arr.T]
                else:
                    raise ValueError("Invalid dataset structure.")
        else:
            x_arr = _np.asarray(x)
            if x_arr.ndim == 1:
                datasets = [x_arr]
            elif x_arr.ndim == 2:
                datasets = [col for col in x_arr.T]
            else:
                raise ValueError(f"Input must be 1D or 2D, got {x_arr.ndim}D.")
        stats = []
        for d in datasets:
            d = _np.asarray(d, dtype=_np.float64)
            stat = {}
            stat["mean"] = _np.mean(d)
            q1, med, q3 = _np.percentile(d, [25, 50, 75])
            iqr = q3 - q1
            if iqr == 0 and autorange:
                whis = (0, 100)
            if _np.iterable(whis) and not isinstance(whis, str):
                loval, hival = _np.percentile(d, whis)
            elif _np.isreal(whis):
                loval = q1 - whis * iqr
                hival = q3 + whis * iqr
            else:
                raise ValueError('whis must be a float or list of percentiles')
            wiskhi = d[d <= hival]
            if len(wiskhi) == 0 or _np.max(wiskhi) < q3:
                stat['whishi'] = q3
            else:
                stat['whishi'] = _np.max(wiskhi)

            wisklo = d[d >= loval]
            if len(wisklo) == 0 or _np.min(wisklo) > q1:
                stat['whislo'] = q1
            else:
                stat['whislo'] = _np.min(wisklo)
            stat['fliers'] = _np.concatenate([d[d < stat['whislo']], d[d > stat['whishi']]])
            stat['q1'], stat['med'], stat['q3'] = q1, med, q3
            stats.append(stat)

        if positions is None:
            positions = list(range(1, 1 + len(stats)))

        if sym is not None:
            if sym == "":
                showfliers = False
            else:
                if flierprops is None:
                    flierprops = {}
                flierprops.update({"fmt": sym})
        if usermedians is not None:
            if len(_np.ravel(usermedians)) != len(stats):
                raise Warning("Length of usermedians does not match number of datasets.")
            for stat, med in zip(stats, usermedians):
                if med is not None:
                    stat["median"] = med
        if manage_ticks and tick_labels is not None:
            if len(tick_labels) != len(stats):
                raise Warning("Length of tick_labels does not match number of datasets.")
            if isinstance(self, Axes):
                self.set_xticks(positions, labels=tick_labels)
            elif isinstance(self, Secondary):
                self._primary.set_xticks(positions, labels=tick_labels)
        return self.bxp(stats, positions=positions, orientation=orientation, widths=widths, showcaps=showcaps, showbox=showbox, showfliers=showfliers, boxprops=boxprops, flierprops=flierprops, medianprops=medianprops, meanprops=meanprops, showmeans=showmeans, capwidths=capwidths, whiskerprops=whiskerprops)
            

    def violin(self, vpstats, positions=None, *, orientation="vertical", widths=0.5, showmeans=False, showextrema=True, showmedians=False, side="both", facecolor=None, linecolor=None):
        req_keys = {"coords", "vals", "mean", "median", "min", "max", "quantiles"}
        if not (isinstance(vpstats, list) and all(isinstance(d, dict) for d in vpstats)):
            raise Warning("vpstats must be a list of dictionaries.")
        if positions is None: positions = list(range(1, 1+len(vpstats)))
        if isinstance(widths, (int, float)): widths = [widths] * len(vpstats)
        if facecolor is None and linecolor is None:
            assert isinstance(self, Axes) or isinstance(self, Secondary)
            facecolor = f"C{self._get_defcol(2)}"
        if facecolor is not None and not isinstance(facecolor, (list)): facecolor = [facecolor] * len(vpstats)
        if linecolor is not None and not isinstance(linecolor, (list)): linecolor = [linecolor] * len(vpstats)
        output = []
        for i in range(len(vpstats)):
            d = vpstats[i]
            if "coords" not in d or "vals" not in d:
                continue
            l, u = None, None
            fac = widths[i] / max(d["vals"]) if len(d["vals"]) > 0 else 1
            fac /= 2
            if side in ["both", "low"]:
                l = positions[i] - fac * d["vals"]
            else: l = positions[i]
            if side in ["both", "high"]:
                u = positions[i] + fac * d["vals"]
            else: u = positions[i]
            lc = linecolor[i] if linecolor is not None else None
            fc = facecolor[i] if facecolor is not None else None
            if orientation == "vertical":
                if lc is not None:
                    if side in ["both", "low"]:
                        self.plot(l, d["coords"], fmt="-", color=lc)
                    if side in ["both", "high"]:
                        self.plot(u, d["coords"], fmt="-", color=lc)
                if fc is not None:
                    output.append(self.fill_betweenx(d["coords"], l, u, color=fc, alpha=0.3))
            else:
                if lc is not None:
                    self.plot(d["coords"], d["vals"], fmt="-", color=lc)
                if fc is not None:
                    if side in ["both", "low"]:
                        self.plot(d["coords"], l, fmt="-", color=lc)
                    if side in ["both", "high"]:
                        self.plot(d["coords"], u, fmt="-", color=lc)
                    output.append(self.fill_between(d["coords"], l, u, color=fc, alpha=0.3))
            points = []
            if showmeans and "mean" in d:
                points.append(d["mean"])
            ls = ""
            if showextrema:
                ls = "-"
                if "min" in d:
                    points.append(d["min"])
                if "max" in d:
                    points.append(d["max"])
            if showmedians and "median" in d:
                points.append(d["median"])
            qs = d.get("quantiles", [])
            if qs is not None:
                for q in qs:
                    points.append(q)
            if points:
                settings = {}
                if orientation == "vertical":
                    if side == "low":
                        settings["mark options"] = {"xshift": "-4pt"}
                    if side == "high":
                        settings["mark options"] = {"xshift": "4pt"}
                    self._plot([positions[i]] * len(points), points, marker="_", ls=ls, color=fc if fc is not None else lc, lw=1, ms=4, settings=settings)
                else:
                    if side == "low":
                        settings["mark options"] = {"yshift": "-4pt"}
                    if side == "high":
                        settings["mark options"] = {"yshift": "4pt"}
                    self._plot(points, [positions[i]] * len(points), marker="|", color=fc if fc is not None else lc, lw=1, ms=4, settings=settings)
        return output

    def violinplot(self, dataset, positions=None, *, orientation="vertical", widths=0.5, showmeans=False, showextrema=True, showmedians=False, quantiles=None, points=100, bw_method="scott", side="both", facecolor=None, linecolor=None):
        if isinstance(dataset, (list, tuple)) and len(dataset) > 0 and isinstance(dataset[0], (list, tuple, _np.ndarray)):
            try:
                datasets = [_np.asarray(ds, dtype=_np.float64) for ds in dataset]
                if any(ds.ndim != 1 for ds in datasets):
                    raise ValueError("Nested datasets must all be 1-dimensional.")
            except (ValueError, TypeError):
                x_arr = _np.asarray(dataset)
                if x_arr.ndim == 2:
                    datasets = [col for col in x_arr.T]
                else:
                    raise ValueError("Invalid dataset structure.")
        else:
            x_arr = _np.asarray(dataset)
            if x_arr.ndim == 1:
                datasets = [x_arr]
            elif x_arr.ndim == 2:
                datasets = [col for col in x_arr.T]
            else:
                raise ValueError(f"Input must be 1D or 2D, got {x_arr.ndim}D.")
        if quantiles is not None and len(quantiles) != len(datasets):
            raise ValueError("Length of quantiles must match number of datasets.")
        elif quantiles is None: quantiles = [[]] * len(datasets)
        if bw_method not in ["scott", "silverman"]: raise ValueError("bw_method must be 'scott' or 'silverman'.")
        def _kde_method(x, coords):
            if _np.all(x[0] == x):
                return (x[0] == coords).astype(float)
            from scipy.stats import gaussian_kde
            kde = gaussian_kde(x, bw_method)
            return kde.evaluate(coords)
        method = _kde_method
        stats = []
        for i in range(len(datasets)):
            d = datasets[i]
            d = _np.asarray(d, dtype=_np.float64)
            stat = {}
            q = quantiles[i]
            if q is not None:
                qs = _np.percentile(d, 100 * _np.asarray(q))
            else:
                qs = []
            coords = _np.linspace(_np.min(d), _np.max(d), points)
            if len(coords) > 0:
                stats.append({
                    "vals": _np.concatenate([_np.zeros(1), method(d, coords), _np.zeros(1)]),
                    "coords": _np.concatenate([[coords[0]], coords, [coords[-1]]]),
                    "mean": _np.mean(d),
                    "median": _np.median(d),
                    "min": _np.min(d),
                    "max": _np.max(d),
                    "quantiles": qs
                })
            else:
                stats.append({"vals": [], "coords": []})
                if stat != {}:
                    stats.append(stat)
        return self.violin(stats, positions=positions, orientation=orientation, widths=widths, showmeans=showmeans, showextrema=showextrema, showmedians=showmedians, side=side, facecolor=facecolor, linecolor=linecolor)

    def text(self, x, y, s, **kwargs):
        kws = {"alpha", "color", "c", "fontsize", "on_top", "size", "backgroundcolor", "horizontalalignment", "ha", "verticalalignment", "va", "rotation", "label"}
        kwargs = self._check_kwargs("text", kws, **kwargs)
        if "fontsize" in kwargs or "size" in kwargs:
            kwargs["fontsize"] = self._tex_fontsize(kwargs.pop("size", kwargs.pop("fontsize")))
        on_top = kwargs.pop("on_top", True)
        if on_top:
            assert self._fig is not None
            coord = self._fig._next_coordinate_name()
            txt = Text(self, x, y, coord, s, **kwargs)
            self._fig._add_text(txt)
        else:
            txt = Text(self, x, y, None, s, **kwargs)
        self._elements[self._get_overlay()].append(txt)

    def annotate(self, text, xy, xytext=None, arrowprops=None, **kwargs):
        kws = {"alpha", "color", "c", "fontsize", "size", "backgroundcolor", "horizontalalignment", "ha", "verticalalignment", "va", "rotation", "label"}
        kwargs = self._check_kwargs("annotate", kws, **kwargs)
        akws = {"arrowstyle", "alpha", "color", "c", "linewidth", "lw", "linestyle", "ls"}
        passing_kwargs = {"alpha", "color", "c"}
        ap0 = {k: kwargs[k] for k in passing_kwargs if k in kwargs}
        if arrowprops is not None:
            arrowprops = self._check_kwargs("annotate: arrowprops", akws, **arrowprops)
        else:
            arrowprops = {}
        arrowprops = ap0 | arrowprops
        assert self._fig is not None
        xa, ya = xy
        if xytext is not None:
            xt, yt = xytext
        else:
            return self.text(xa, ya, text, **kwargs)
        ca = self._fig._next_coordinate_name()
        ct = self._fig._next_coordinate_name()
        txt = Text(self, xt, yt, ct, text, **kwargs)
        self._fig._add_text(txt)
        arr = Arrow(self, xa, ya, xt, yt, ca, ct, **arrowprops)
        self._fig._add_arrow(arr)
        self._elements[self._get_overlay()].append(txt)
        self._elements[self._get_overlay()].append(arr)

    def magnify(self, x_p, y_p, x_m, y_m, zoom, size, **kwargs):
        kws = {"shape", "connect"}
        kwargs = self._check_kwargs("magnify", kws, **kwargs)
        assert self._fig is not None
        n = self._fig._add_spy(zoom, size, **kwargs)
        self._coordinates.update({f"spypoint{n}": (x_p,y_p)})
        self._coordinates.update({f"spyviewr{n}": (x_m,y_m)})

    def set_axis_off(self):
        self._axis_options["hide axis"] = None

    def _add_legend_entries(self):
        if self._add_legend == []: return ""
        axs, labs = self._add_legend
        output = ""
        if len(axs) != len(labs):
            print("Legend: different number of plots and labels, ignoring.")
            return ""
        for i in range(len(axs)):
            output += f"\n\\addlegendimage{{{axs[i]._style_string().replace('\n', ' ')}}}"
            if self._legend_lab_col:
                output += f"\\addlegendentry[{self._legend_lab_col}]{{{tex_text(labs[i])}}}"
            else:
                output += f"\\addlegendentry{{{tex_text(labs[i])}}}"
        return output
        
    def _content_tex(self, filename):
        if self._virtual:
            return ""
        for which in ["xmin", "xmax", "ymin", "ymax"]:
            self._get_range(which)
        element_strings = {i: "\n".join(e._to_tex(filename, self._legend_lab_col) for e in self._elements[i]) for i in self._elements.keys()}
        if self._legend_on:
            element_strings[self._get_overlay()] += self._add_legend_entries()
        for coord in self._coordinates:
            x,y = self._coordinates[coord]
            element_strings[self._get_overlay()] += f"\n\\coordinate ({coord}) at ({x},{y});"
        return element_strings
    
    def _get_hard_range(self,which):
        arg = f"{which[0]}mode"
        mode = "lin"
        if arg in self._axis_options:
            mode = self._axis_options[arg]
        if which in self._axis_options:
            other = which.replace("min", "max") if "min" in which else which.replace("max", "min")
            if other in self._axis_options and (("min" in which and self._axis_options[which] > self._axis_options[other]) or ("max" in which and self._axis_options[which] < self._axis_options[other])):
                for e in self._get_all_elements():
                    e._filter(other, self._axis_options[which])
            else:
                for e in self._get_all_elements():
                    e._filter(which, self._axis_options[which])
            return (self._axis_options[which], mode)
        return None, mode
    
    def _get_range(self, which):
        arg = f"{which[0]}mode"
        mode = "lin"
        if arg in self._axis_options:
            mode = self._axis_options[arg]
        common = self._get_all_elements().copy()
        if "x" in which and isinstance(self,Axes) and self._secondary_y:
            common += self._secondary_y._get_all_elements()
        if which in self._axis_options and isinstance(self._axis_options[which], (int, float)):
            other = which.replace("min", "max") if "min" in which else which.replace("max", "min")
            if other in self._axis_options and (("min" in which and self._axis_options[which] > self._axis_options[other]) or ("max" in which and self._axis_options[which] < self._axis_options[other])):
                for e in common:
                    e._filter(other, self._axis_options[which])
            else:
                for e in common:
                    e._filter(which, self._axis_options[which])
            return (self._axis_options[which], True, mode)
        values = [e._get_erange(which) for e in common]
        if which in self._preferred_lims:
            values.append(self._preferred_lims[which])
        values = [v for v in values if v is not None]
        if isinstance(self, Axes) and self._imshow is not None:
            im = self._imshow[0][0]
            dims = _np.shape(im)
            bounds = [0, dims[1], 0, dims[0]]
            if "extent" in self._imshow[1]:
                bounds = self._imshow[1]["extent"]
            xm, xM, ym, yM = bounds
            if "xmin" in which:
                values.append(xm)
            elif "xmax" in which:
                values.append(xM)
            elif "ymin" in which:
                values.append(ym)
            elif "ymax" in which:
                values.append(yM)
        if not values:
            return (None, False, mode)
        if "min" in which:
            return (min(values), False, mode)
        return (max(values), False, mode)
    
    def _get_limit(self, which):
        arg = f"{which[0]}mode"
        mode = "lin"
        base = 10
        if arg in self._axis_options:
            mode = self._axis_options[arg]
            arg = f"log basis {which[0]}"
            if arg in self._axis_options:
                base = self._axis_options[arg]
        if which in self._axis_options:
            return self._axis_options[which], mode, base
        else: return None, mode, base

    def _set_range(self, which, value):
        self._axis_options[which] = value
        if isinstance(self, Axes):
            if which == "xmin":
                self._ext_xmin = True
            if which == "xmax":
                self._ext_xmax = True
        if which == "ymin":
            self._ext_ymin = True
        if which == "ymax":
            self._ext_ymax = True
        for e in self._get_all_elements():
            e._filter(which, value)

    def _add_col(self, r,g,b):
        assert self._fig is not None
        self._fig._add_col(r,g,b)

    def set(self, **kwargs):
        defined = {"ylim": self.set_ylim, "ylabel": self.set_ylabel, "yscale": self.set_yscale, "yticklabels": self.set_yticklabels, "yticks": self.set_yticks}
        for attr in defined:
            if attr in kwargs:
                defined[attr](kwargs.pop(attr))

    def _not_hidable(self):
        if isinstance(self, Secondary):
            self._primary._not_hidable()
        elif isinstance(self, Axes):
            self._hidable = False

    def _inverted_axis(self, which):
        if self._axis_options.get(f"{which} dir") == "reverse": pass
        elif which == "x" and isinstance(self, Axes):
            self._axis_options["x dir"] = "reverse"
            if isinstance(self._axis_options.get("xmin"), (int, float)) and isinstance(self._axis_options.get("xmax"), (int, float)):
                if self._axis_options.get("xmin") > self._axis_options.get("xmax"):
                    self._axis_options["xmin"], self._axis_options["xmax"] = self._axis_options.get("xmax"), self._axis_options.get("xmin")
            if self._secondary_y is not None:
                self._secondary_y._axis_options["x dir"] = "reverse"
                if isinstance(self._secondary_y._axis_options.get("xmin"), (int, float)) and isinstance(self._secondary_y._axis_options.get("xmax"), (int, float)):
                    if self._secondary_y._axis_options.get("xmin") > self._secondary_y._axis_options.get("xmax"):
                        self._secondary_y._axis_options["xmin"], self._secondary_y._axis_options["xmax"] = self._secondary_y._axis_options.get("xmax"), self._secondary_y._axis_options.get("xmin")
        elif which == "y":
            self._axis_options["y dir"] = "reverse"
            if isinstance(self._axis_options.get("ymin"), (int, float)) and isinstance(self._axis_options.get("ymax"), (int, float)):
                ymin, ymax = self._axis_options.get("ymin"), self._axis_options.get("ymax")
                assert isinstance(ymin, (int, float)) and isinstance(ymax, (int, float))
                if ymin > ymax:
                    self._axis_options["ymin"], self._axis_options["ymax"] = ymax, ymin

    def _remove_graph(self, e):
        print(e)
        for overlay in self._elements:
            if e in self._elements[overlay]:
                self._elements[overlay].remove(e)
                del e
                break

class Axes(BaseAxes):
    def __init__(self, nrows, ncols, index, fig, projection):
        super().__init__()
        self._left = False
        self._neigh = None
        
        self._placeholder = False
        if index < 0:
            self._placeholder = True
            index = -index
        self._nrows = nrows
        self._ncols = ncols
        self._index = index - 1
        self._row = self._index // self._ncols
        self._col = self._index - self._row * self._ncols

        self._fig = fig
        self._style = self._fig._style
        self._imshow = None

        self._defcol_counter = {0: 0} # 0 - std, 1 - fill between, 2 - violins
        self._colorbar: dict[int, None|str] = {0: None}
        self._cbar_v = False
        self._cbar_h = False
        self._projection = projection

        self._ext_xmin = False
        self._ext_xmax = False

        self._int_xmin = None
        self._int_xmax = None

        self._hidable = True

        self._new_pos(nrows, ncols, index)

        self._secondary_y = None

        self._width = None
        self._height = None
        if self._fig._get_width():
            self._width= f"{self._fig._get_width() / ncols}cm"
        if self._fig._get_height():
            self._height = f"{self._fig._get_height() / nrows}cm"

        self._xticks = True

        self._style_defaults()

    def _new_pos(self, nrows, ncols, index):
        self._nrows = nrows
        self._ncols = ncols
        self._index = index - 1
        self._row = self._index // self._ncols
        self._col = self._index - self._row * self._ncols

        def _posit_string(): # returns neighbour, neighbour corner, anchor
            i = self._index
            if i == 0:
                return None
            if self._col == 0:
                self._neigh = i - self._ncols
                self._left = True
                return self._neigh, "south", "north"
            self._neigh = i - 1
            return self._neigh, "east", "west"

        self._axis_options["alias" if TikzConfig.USE_GROUPPLOTS else "name"] = f"p{index-1}"
        pos = _posit_string()
        if pos is not None and not TikzConfig.USE_GROUPPLOTS:
            self._axis_options["at"] = f"{{(p{self._neigh}.{pos[1]})}}"
            self._axis_options["anchor"] = pos[2]

    def _style_defaults(self):
        _gs = self._style._get_grid_cycle()
        if _gs is not None:
            self.grid(**_gs)
        _bcgnd = self._style._get_background_cycle()
        if _bcgnd is not None:
            self._axis_options["axis background/.style"] = f"{{{_bcgnd}}}"
        _add_settgs = copy.deepcopy(self._style._get_additional_settings())
        if _add_settgs is not None:
            self._axis_options = _add_settgs | self._axis_options

    def _update_size(self, w=None, h=None):
        prim_size = self._fig._get_prim_size(self)
        if w is not None:
            self._width = f"{w}cm"
            self._axis_options["width"] = self._width
        elif self._fig._get_width():
            self._width= f"{prim_size[0]}cm"
        if h is not None:
            self._height = f"{h}cm"
            self._axis_options["height"] = self._height
        elif self._fig._get_height():
            self._height = f"{prim_size[1]}cm"

    def _extend_axis(self, width, height):
        self._extend = self._width, self._height
        self._width, self._height = width, height

    def _update_placeholder_size(self, width, height):
        self._extend = (width, height)

    def contourf(self, *args, **kwargs):
        kws = {"levels", "alpha", "cmap", "colors", "vmin", "vmax"}
        kwargs = self._check_kwargs("contour", kws, **kwargs)
        X = Y = Z = None
        if len(args) == 1:
            Z = _np.atleast_2d(args[0])
            X, Y = _np.meshgrid(range(Z.shape[1]), range(Z.shape[0]))
        elif len(args) == 3:
            X, Y, Z = (_np.atleast_1d(a) for a in args)
        else:
            raise Warning("Invalid number of arguments for contour. Expected 1 or 3 arguments.")
        levels = kwargs.pop("levels", None)
        if levels is None:
            if "colors" in kwargs and isinstance(kwargs["colors"], list):
                levels = len(kwargs["colors"])
            else:
                levels = min(7, _np.sqrt(len(X.flatten()))//5)
        vmin = kwargs.pop("vmin", _np.min(Z))
        vmax = kwargs.pop("vmax", _np.max(Z))
        if isinstance(levels, int):
            levels = _np.linspace(vmin, vmax, 2*levels+1, endpoint=True)[1::2]
        if "colors" in kwargs:
            colors = kwargs.pop("colors")
            if isinstance(colors, list):
                trgts = None if _np.isclose(_np.min(_np.diff(levels)), _np.max(_np.diff(levels))) else levels
                kwargs["cmap"] = colors
                cb = Colorbar(cmap=colors, lower=vmin, upper=vmax, targets=trgts)
                self.imshow(Z, levels=levels, colors=colors, extent=[_np.min(X), _np.max(X), _np.min(Y), _np.max(Y)], origin='lower', contourf=True, **kwargs)
            else:
                raise Warning("Invalid 'colors' argument. Must be a list of colors.")
        else:
            cmap = kwargs.pop("cmap", "viridis")
            cb = Colorbar(cmap=cmap, lower=vmin, upper=vmax)
            self.imshow(Z, levels=levels, cmap=cmap, extent=[_np.min(X), _np.max(X), _np.min(Y), _np.max(Y)], origin='lower', contourf=True, **kwargs)
        cm = None
        if cb is not None:
            if self._cmap_bar.get(self._get_overlay(), None) is not None and self._cmap_bar[self._get_overlay()] != cb:
                self._get_free_overlay(cb=cb)
            self._cmap_bar[self._get_overlay()] = cb
            cm = cb._cmap
        return (self, cm, vmin, vmax)

    def matshow(self, Z, **kwargs):
        Z = _np.atleast_2d(Z)
        if Z.ndim != 2:
            raise Warning("Input Z must be a 2D array.")
        extent = [0, Z.shape[1], 0, Z.shape[0]]
        try: # pgfplots first
            X, Y = _np.meshgrid(range(Z.shape[1]), range(Z.shape[0]))
            if Z.shape[0] * Z.shape[1] > TikzConfig.MAX_POINTS_PER_ELEMENT:
                raise Warning("Matrix too large for pgfplots. Using imshow instead.")
            kws = {"cmap", "vmin", "vmax", "alpha", "labels", "label_color", "label_size", "extent", "origin"}
            kwrgs = self._check_kwargs("matshow", kws, **kwargs)
            if "extent" in kwrgs:
                extent = kwrgs["extent"]
                xm, xM, ym, yM = extent
                X, Y = _np.meshgrid(_np.linspace(xm, xM, Z.shape[1]), _np.linspace(ym, yM, Z.shape[0]))
            settings = {}
            if "origin" in kwrgs:
                if kwrgs["origin"] == "lower":
                    settings["matrix plot*"] = None
                    #Z = _np.flipud(Z)
                elif kwrgs["origin"] == "upper":
                    settings["matrix plot"] = None
                else:
                    raise Warning("Invalid origin. Must be 'upper' or 'lower'.")
            else:
                settings["matrix plot"] = None
            settings["mesh/cols"] = Z.shape[1]
            settings["point meta"] = "explicit"
            if kwrgs.get("labels", False):
                settings["nodes near coords"] = None
                settings["nodes near coords align"] = "center"
                st = {}
                if "label_color" in kwrgs:
                    st["color"] = self._match_color(kwrgs["label_color"])
                if "label_size" in kwrgs:
                    st["font"] = self._tex_fontsize(kwrgs["label_size"])
                if st != {}:
                    settings["node near coord style"] = st
            settings["meta"] = Z.flatten()
            cb = None
            if "cmap" in kwrgs:
                cmap = kwrgs["cmap"]
                cb = Colorbar(cmap=cmap, lower=kwrgs.get("vmin", _np.nanmin(Z)), upper=kwrgs.get("vmax", _np.nanmax(Z)))
            self._axis_options["enlargelimits"] = "false"
            return self._plot(X.flatten(), Y.flatten(), settings=settings, cb=cb)
        except:
            kwargs.pop("labels", None)
            kwargs.pop("label_color", None)
            kwargs.pop("label_size", None)
            if kwargs.get("origin", "upper") == "upper":
                Z = _np.flipud(Z)
                self._later_reverse_y = not self._later_reverse_y
            self.imshow(Z, extent=kwargs.get("extent", extent), **kwargs)
            return (self, kwargs.get("cmap", "viridis"), kwargs.get("vmin", _np.nanmin(Z)), kwargs.get("vmax", _np.nanmax(Z)))

    def loglog(self, x, y, *args, **kwargs):
        kws = {"base", "fmt", "alpha", "color", "c", "linestyle", "ls", "linewidth", "lw", "marker", "markersize", "ms", "label"}
        kwargs = self._check_kwargs("loglog", kws, **kwargs)
        self._axis_options["xmode"] = "log"
        self._axis_options["ymode"] = "log"
        if "base" in kwargs:
            base = kwargs["base"]
            self._axis_options["log basis x"] = base
            self._axis_options["log basis y"] = base
        return self._plot(x, y, **kwargs)

    def semilogx(self, x, y, *args, **kwargs):
        kws = {"base", "fmt", "alpha", "color", "c", "linestyle", "ls", "linewidth", "lw", "marker", "markersize", "ms", "label"}
        kwargs = self._check_kwargs("semilogx", kws, **kwargs)
        self._axis_options["xmode"] = "log"
        if "base" in kwargs:
            self._axis_options["log basis x"] = kwargs["base"]
        return self._plot(x, y, **kwargs)

    def imshow(self, *args, **kwargs):
        #kws = {"fmt", "alpha", "color", "c", "linestyle", "ls", "linewidth", "lw", "marker", "markersize", "ms", "label"}
        #kwargs = self._check_kwargs("imshow", kws, **kwargs)
        self._imshow = (args, kwargs)
        self._axis_options["enlargelimits"] = "false"
        #self._fig._add_global("\\pgfplotsset{set layers}")
        data = args[0]
        m, M = _np.nanmin(data), _np.nanmax(data)
        if "cmap" in kwargs:
            cmap = kwargs["cmap"]
        else:
            cmap = "viridis"
        cb = Colorbar(cmap=cmap, lower=kwargs.get("vmin", m), upper=kwargs.get("vmax", M))
        if self._cmap_bar.get(self._get_overlay(), None) is not None and self._cmap_bar[self._get_overlay()] != cb:
            self._get_free_overlay(cb=cb)
        self._cmap_bar[self._get_overlay()] = cb
        return (self, cmap, m, M)

    def hist2d(self, x, y, bins=10, **kwargs):
        kws = {"range", "density", "weights", "cmin", "cmax", "alpha", "cmap", "vmin", "vmax"}
        kwargs = self._check_kwargs("hist2d", kws, **kwargs)
        h, xedges, yedges = _np.histogram2d(x, y, bins=bins, range=kwargs.pop("range", None), density=kwargs.pop("density", False), weights=kwargs.pop("weights", None))
        cmin, cmax = kwargs.pop("cmin", None), kwargs.pop("cmax", None)
        if cmin is not None:
            h[h < cmin] = None
        if cmax is not None:
            h[h > cmax] = None
        im = self.imshow(h.T, extent=[xedges[0], xedges[-1], yedges[0], yedges[-1]], origin='lower', **kwargs)
        return h, xedges, yedges, im
    
    def twinx(self):
        if self._projection in ["polar", "smith"]:
            raise Exception("Cannot create twinx() on non-normal projection.")
        self._secondary_y = Secondary(self)
        self._ext_xmin = self._ext_xmax = True
        self.tick_params(axis="y", right=False)
        return self._secondary_y
    
    def _export_imshow(self, *args, **kwargs):
        if "xmode" in self._axis_options and self._axis_options["xmode"] == "log":
            base = 10
            if "log basis x" in self._axis_options:
                base = self._axis_options["log basis x"]
            _plt.xscale("log", base=base)
        if "ymode" in self._axis_options and self._axis_options["ymode"] == "log":
            base = 10
            if "log basis y" in self._axis_options:
                base = self._axis_options["log basis y"]
            _plt.yscale("log", base=base)
        _plt.axis("off")
        if kwargs.pop("contourf", False):
            kwargs.pop("extent", None)
            kwargs.pop("origin", None)
            _plt.contourf(*args, **kwargs)
        else:
            _plt.imshow(*args, **kwargs)
        if self._axis_options.get("x dir") == "reverse":
            _plt.gca().invert_xaxis()
        if self._axis_options.get("y dir") == "reverse":
            _plt.gca().invert_yaxis()
        im_name = f"{str(main_name()[1]).removesuffix('.py')}_{TikzConfig.IMSHOW_SAVENAME}{_next_imshow_num()}.pdf"
        _plt.savefig(im_name, bbox_inches='tight', pad_inches=0)
        _plt.close()
        return im_name

    def _axis_option_string(self):
        if ("xmin" in self._axis_options and "xmax" in self._axis_options and self._axis_options["xmin"] > self._axis_options["xmax"]) or self._later_reverse_x:
            self._inverted_axis("x")
        if ("ymin" in self._axis_options and "ymax" in self._axis_options and self._axis_options["ymin"] > self._axis_options["ymax"]) or self._later_reverse_y:
            self._inverted_axis("y")
        if self._elements[self._get_overlay()] == [] and self._get_overlay() > 0:
            del self._elements[self._get_overlay()]
        if self._get_overlay() > 0:
            self._ext_xmax = self._ext_xmin = self._ext_ymax = self._ext_ymin = True
            if self._legend_on:
                self._overlay_legend = True
                self._legend_on = False
        alias = self._axis_options.pop("alias", self._axis_options.pop("name", None))
        if "width" not in self._axis_options or "height" not in self._axis_options:
            self._update_size()
        if self._width:
            self._axis_options["width"] = self._width
        if self._height:
            self._axis_options["height"] = self._height
        if not TikzConfig.USE_GROUPPLOTS:
            if self._left:
                self._axis_options["yshift"] = f"-{self._fig._get_spacing(self._row, self._col)}cm"
            else:
                self._axis_options["xshift"] = f"{self._fig._get_spacing(self._row, self._col)}cm"
        if self._imshow:
            im = self._imshow[0][0]
            dims = _np.shape(im)
            bounds = [0, dims[1], 0, dims[0]]
            if "extent" in self._imshow[1]:
                bounds = self._imshow[1]["extent"]
            xm, xM, ym, yM = bounds
            if "xmin" in self._axis_options and self._axis_options["xmin"] is not None and self._axis_options["xmin"] > xm:
                xm = self._axis_options["xmin"]
                im = im[:, int((xm-bounds[0])/(bounds[1]-bounds[0])*dims[1]):]
            if "xmax" in self._axis_options and self._axis_options["xmax"] is not None and self._axis_options["xmax"] < xM:
                xM = self._axis_options["xmax"]
                im = im[:, :int((xM-bounds[0])/(bounds[1]-bounds[0])*dims[1])]
            if "ymin" in self._axis_options and self._axis_options["ymin"] is not None and self._axis_options["ymin"] > ym:
                ym = self._axis_options["ymin"]
                im = im[int((ym-bounds[2])/(bounds[3]-bounds[2])*dims[0]):, :]
            if "ymax" in self._axis_options and self._axis_options["ymax"] is not None and self._axis_options["ymax"] < yM:
                yM = self._axis_options["ymax"]
                im = im[:int((yM-bounds[2])/(bounds[3]-bounds[2])*dims[0]), :]
            im_set = (im, *self._imshow[0][1:])
            if self._virtual:
                im_name = ""
            else:
                im_name = self._export_imshow(*im_set, **self._imshow[1]).replace(r"\\", r"/")
            if self._axis_options.get("x dir") == "reverse":
                xm, xM = xM, xm
            if self._axis_options.get("y dir") == "reverse":
                ym, yM = yM, ym
            self._elements[0].insert(0, Graph(self, f"graphics [xmin={xm}, xmax={xM}, ymin={ym}, ymax={yM}] {{{im_name}}}", settings={}, xerr=None, yerr=None, onlayer="axis background"))
        if self._hidable and self._get_all_elements() == [] and self._secondary_y is None:
            self._axis_options["hide axis"] = None
        axis_opt_str: dict[int, str] = {0: "", 1: "", 2: "", 3: ""} # 0 - lower, 1 - any, 2 - top, 3 - single
        def _add_to_ax_opt(which: int|Iterable[int], entry:str):
            if isinstance(which, int):
                axis_opt_str[which] += entry
            else:
                for i in which:
                    axis_opt_str[i] += entry
        if TikzConfig.SCHOOL_AXIS:
            axis_opt_str[1] += f",\n axis lines=middle,\n xlabel style={{at={{(ticklabel* cs:{1+TikzConfig.SCHOOL_AXIS_LABEL_MARGIN})}},anchor=north}},\n ylabel style={{at={{(ticklabel* cs:{1+TikzConfig.SCHOOL_AXIS_LABEL_MARGIN})}},anchor=east}}"
            axis_opt_str[2] += f",\n axis lines=middle,\n xlabel style={{at={{(ticklabel* cs:{1+TikzConfig.SCHOOL_AXIS_LABEL_MARGIN})}},anchor=north}},\n ylabel style={{at={{(ticklabel* cs:{1+TikzConfig.SCHOOL_AXIS_LABEL_MARGIN})}},anchor=east}}"
            if ("xmin" in self._axis_options and self._axis_options["xmin"] == 0) or ("xmax" in self._axis_options and self._axis_options["xmax"] == 0):
                self._axis_options["extra x ticks"] = r"{0}"
            if ("ymin" in self._axis_options and self._axis_options["ymin"] == 0) or ("ymax" in self._axis_options and self._axis_options["ymax"] == 0):
                self._axis_options["extra y ticks"] = r"{0}"
        if TikzConfig.USE_GROUPPLOTS:
            if "set layers" in self._axis_args:
                self._axis_args.remove("set layers")
            if TikzConfig.SCHOOL_AXIS:
                axis_opt_str[2] += f",\n set layers,\n axis line style={{on layer=axis foreground}}"
                _add_to_ax_opt((0,1), ",\n set layers")
            else:
                if self._get_all_elements() != []:
                    axis_opt_str[2] += f",\nset layers=standard, cell picture=true, grid style={{on layer=axis grid}}"
                    _add_to_ax_opt((0,1), "set layers=standard")
        if self._axis_args and not (self._hidable and self._get_all_elements() == [] and self._secondary_y is None):
            axis_opt_str[2] = ",\n".join(self._axis_args) + axis_opt_str[2]
            if "set layers" in self._axis_args:
                _add_to_ax_opt((0,1), ",\n set layers")
        if self._ext_xmin or self._ext_xmax:
            lower = self._get_range("xmin")
            upper = self._get_range("xmax")
            xm, xM = self._fig._range_setting(lower[0], upper[0], lower[2])
            if self._ext_xmin:
                self._axis_options["xmin"] = self._fig._next_limname("xmin", self._axis_options.get("xmin", xm))
            if self._ext_xmax:
                self._axis_options["xmax"] = self._fig._next_limname("xmax", self._axis_options.get("xmax", xM))
        elif self._int_xmin is not None or self._int_xmax is not None:
            lower = self._get_range("xmin")
            upper = self._get_range("xmax")
            if self._int_xmin is not None and (lower[0] is None or lower[0] >= self._int_xmin):
                self._axis_options["xmin"] = self._int_xmin
            if self._int_xmax is not None and (upper[0] is None or upper[0] <= self._int_xmax):
                self._axis_options["xmax"] = self._int_xmax
        if self._ext_ymin or self._ext_ymax:
            lower = self._get_range("ymin")
            upper = self._get_range("ymax")
            ym, yM = self._fig._range_setting(lower[0], upper[0], lower[2])
            if self._ext_ymin:
                self._axis_options["ymin"] = self._fig._next_limname("ymin", self._axis_options.get("ymin", ym))
            if self._ext_ymax:
                self._axis_options["ymax"] = self._fig._next_limname("ymax", self._axis_options.get("ymax", yM))
        elif self._int_ymin is not None or self._int_ymax is not None:
            lower = self._get_range("ymin")
            upper = self._get_range("ymax")
            if self._int_ymin is not None and (lower[0] is None or lower[0] >= self._int_ymin):
                self._axis_options["ymin"] = self._int_ymin
            if self._int_ymax is not None and (upper[0] is None or upper[0] <= self._int_ymax):
                self._axis_options["ymax"] = self._int_ymax
        if self._axis_options:
            axis_opt_str[3] = axis_opt_str[2]
            for k in axis_opt_str:
                if axis_opt_str[k] and not axis_opt_str[k].endswith(",\n"):
                    axis_opt_str[k] += ",\n"
            for k, v in self._axis_options.items():
                if v != {}:
                    entry = self._parse_entry(k,v)
                    axis_opt_str[3] += entry + ",\n"
                    to_back = ["grid"]
                    if any(q in k for q in to_back):
                        axis_opt_str[0] += entry + ",\n"
                    else:
                        axis_opt_str[2] += entry + ",\n"
                    if k in ["xmin", "xmax", "ymin", "ymax", "xmode", "ymode", "log basis x", "log basis y", "width", "height", "at"]:
                        _add_to_ax_opt((0,1), entry + ",\n")
        axis_opt_str[0] += "axis line style={draw=none},\n tick style={draw=none},\n minor tick style={draw=none},\n xticklabels={},\n yticklabels={},\n"
        for k in axis_opt_str:
            axis_opt_str[k] = axis_opt_str[k].removesuffix(",,\n").strip("\n")
        adds = {}
        for c in self._elements.keys():
            adds[c] = ""
            if self._colorbar.get(c, None) is not None:
                adds[c] += self._colorbar[c]
            elif self._cmap_bar.get(c, None) is not None:
                cm = self._cmap_bar[c]
                assert isinstance(cm, Colorbar)
                adds[c] += f"colormap={cm._generate_tex_colormap(cm._cmap)},\n"
        axis_opt_str[1] = "hide axis,\n" + axis_opt_str[1]
        return axis_opt_str, alias, adds

    def _parse_entry(self, k, v):
        if v is None:
            return f"{k}"
        if isinstance(v, dict):
            return f"{k}={{" + ",\n".join(f"{kk}={vv}" for kk, vv in v.items() if vv != {}) + "}"
        return f"{k}={v}"
    
    def _margins(self):
        left = TikzConfig.LEFT_PADDING + TikzConfig.YTICK_PADDING * self._yticks + TikzConfig.Y_LABEL_PADDING * ("ylabel" in self._axis_options)
        right = TikzConfig.RIGHT_PADDING + TikzConfig.CBAR_X_MARGIN * self._cbar_v
        top = TikzConfig.TOP_PADDING + TikzConfig.TITLE_PADDING * ("title" in self._axis_options)
        bottom = TikzConfig.BOTTOM_PADDING  + TikzConfig.XTICK_PADDING * self._xticks + TikzConfig.X_LABEL_PADDING * ("xlabel" in self._axis_options) + TikzConfig.CBAR_Y_MARGIN * self._cbar_h
        if self._secondary_y is not None:
            right += self._secondary_y._padding()

        return left, right, top, bottom

    def _simulated_margins(self, preambule):
        if self._placeholder:
            return 0,0,0,0,0,0
        self._virtual = True
        from .border_finder import _get_sizes
        self._ext_xmin = self._ext_xmax = self._ext_ymin = self._ext_ymax = True
        main, alias, adds = self._axis_option_string()
        aux = main[1]
        main = main[2]
        if not self._fig._tight_params.get("ignore_colorbars", False) and 0 in adds:
            main += adds[0]
        main = r"""\begin{axis}[""" + main + r"]" + r"\end{axis}" + "\n"
        if self._secondary_y is not None:
            main2 = self._secondary_y._axis_option_string()
            aux2 = main2[1]
            main2 = main2[2]
            main2 = r"""\begin{axis}[""" + main2 + r"]" + r"\end{axis}" + "\n"
            main += main2
        for k in adds:
            if k == 0: continue
            if adds[k] != "":
                main += r"\begin{axis}[" + f"at={{({alias}.south west)}}," + aux.replace("set layers=standard", "") + adds[k] + r"]" + r"\end{axis}" + "\n"
        lims = self._fig._lims
        for k in lims:
            for j in lims[k]:
                if lims[k][j] is None:
                    main = main.replace(f"{j.removeprefix('\\')[:4]}={j},\n", "")
                else:
                    main = main.replace(j, f"{lims[k][j]}")
        return _get_sizes(main, preambule, alias)
    
    def _get_row(self):
        return self._row
    def _get_col(self):
        return self._col
    def _get_nrows(self):
        return self._nrows
    def _get_ncols(self):
        return self._ncols
    def _get_defcol(self, index = 0):
        if index not in self._defcol_counter:
            self._defcol_counter[index] = 0
        self._defcol_counter[index] += 1
        return self._defcol_counter[index] - 1
    def _show_colorbar(self, cbar, cbar_s, horizontal=False):
        overlay = [k for k in self._cmap_bar if self._cmap_bar[k] is cbar]
        if len(overlay) == 0:
            overlay = 0
        else:
            overlay = overlay[0]
        self._colorbar[overlay] = ",\n" + cbar_s
        if horizontal:
            self._cbar_h = True
        else:
            self._cbar_v = True
    def _get_index(self):
        return self._index

    def _add_cbar(self, cbar):
        if self._cmap_bar.get(self._get_overlay(), None) is None:
            self._cmap_bar[self._get_overlay()] = cbar
        elif self._cmap_bar[self._get_overlay()] is cbar:
            self._get_free_overlay(cb=cbar)
            self._cmap_bar[self._get_overlay()] = cbar
    
    def _to_tex(self, filename, single):
        for k,v in self._elements.items():
            if k in self._bar_labels and len(self._bar_labels[k]) > 0:
                if k in self._overlay_special and ("xbar stacked" in self._overlay_special[k] or "ybar stacked" in self._overlay_special[k]):
                    self._overlay_special[k].update({"nodes near coords": None})
                    for e in self._elements[k].copy():
                        if e not in self._bar_labels[k]:
                            self.bar_label(e, labels=[])
                    for e in self._elements[k]:
                        self._bar_labels[k][e]["stacked"] = True
                for e in self._bar_labels[k]:
                    e._add_bar_labels(**self._bar_labels[k][e])
            """if isinstance(v, list) and len(v) > 1:
                reference = getattr(v[0], "_settings", {}) or {}
                common_style = {s: val for s, val in reference.items() if all((getattr(obj, "_settings", {}) or {}).get(s) == val for obj in v[1:])}
                forbidden = {"draw", "fill", "xbar", "ybar"}
                for f in forbidden:
                    common_style.pop(f, None)
                for key, val in common_style.items():
                    for e in v:
                        e._settings.pop(key, None)
                    self._overlay_special[k].update({key: val}) """
        lines = []
        lines2 = []
        if self._projection == "polar":
            self._fig._add_required_package("\\usepgfplotslibrary{polar}")
        elif self._projection == "smith":
            self._fig._add_required_package("\\usepgfplotslibrary{smithchart}")
        ax_opt, alias, adds = self._axis_option_string()
        aux_ax = ax_opt[1]
        if len (self._elements) <= 1:
            main_ax = ax_opt[3]
        else:
            main_ax = ax_opt[2]
        contents = self._content_tex(filename)
        if self._extend is not None:
            lines.append(f"\\nextgroupplot[alias={alias}, width={self._extend[0]}cm, height={self._extend[1]}cm, hide axis]")
            for i in self._elements.keys():
                spec = ",\n".join([self._parse_entry(k, v) for k, v in self._overlay_special.get(i, {}).items()]) + "," if i in self._overlay_special else ""
                spec = spec.strip("\n")
                if self._projection == "polar":
                    lines2.append("\\begin{polaraxis}["+ f"\n at={{({alias}.south west)}},")
                elif self._projection == "smith":
                    lines2.append("\\begin{smithchart}["+ f"\n at={{({alias}.south west)}},")
                else:
                    lines2.append("\\begin{axis}[" + f"\n at={{({alias}.south west)}},")
                if TikzConfig.SCALE_ONLY_AXIS:
                    lines2.append("scale only axis,")
                if i == self._get_overlay():
                    if i in adds and adds[i] != "":
                        addit = adds[i]
                        addit = addit.replace(f"at={{({alias}", f"at={{({alias}a")
                        addit = f"alias={alias}a,\n" + addit
                        lines2.append(f"{main_ax}{spec+addit}\n]")
                    else:
                        lines2.append(f"{main_ax}{spec}\n]")
                else:
                    if i == 0:
                        lines2.append(f"{ax_opt[0]}{spec}\n]")
                    else:
                        lines2.append(f"{aux_ax}{spec}\n]")
                lines2.append(contents[i])
                if i == self._get_overlay() and self._overlay_legend:
                    lines2 += self._overlay_legend_entries
                    add_l = self._add_legend_entries()
                    if add_l:
                        lines2.append(add_l)
                if self._projection == "polar":
                    lines2.append("\\end{polaraxis}")
                elif self._projection == "smith":
                    lines2.append("\\end{smithchart}")
                else:
                    lines2.append("\\end{axis}")
                    if self._secondary_y is not None:
                        ax_opt2 = self._secondary_y._axis_option_string()
                        aux_ax2 = ax_opt2[1]
                        if len (self._secondary_y._elements) <= 1:
                            main_ax2 = ax_opt2[3]
                        else:
                            main_ax2 = ax_opt2[2]
                        contents2 = self._secondary_y._content_tex(filename)
                        for i in self._secondary_y._elements.keys():
                            lines2.append("\\begin{axis}[")
                            if TikzConfig.SCALE_ONLY_AXIS:
                                lines2.append("scale only axis,")
                            spec = ",\n".join([self._parse_entry(k, v) for k, v in self._secondary_y._overlay_special.get(i, {}).items()]) + "," if i in self._secondary_y._overlay_special else ""
                            if i in adds:
                                spec += adds[i]
                            spec = spec.strip("\n")
                            if i == sorted(self._secondary_y._elements.keys())[-1]:
                                lines2.append(f"{main_ax2}{spec}\n]")
                            else:
                                if i == 0:
                                    lines2.append(f"{ax_opt2[0]}{spec}\n]")
                                else:
                                    lines2.append(f"{aux_ax2}{spec}\n]")
                            lines2.append(contents2[i])
                            if i == sorted(self._secondary_y._elements.keys())[-1]:
                                lines2 += self._secondary_y._overlay_legend_entries
                                add_l = self._secondary_y._add_legend_entries()
                                if add_l:
                                    lines2.append(add_l)
                            lines2.append("\\end{axis}")
        elif self._projection in ["polar", "smith"] and TikzConfig.USE_GROUPPLOTS and not single:
            lines.append(f"\\nextgroupplot[alias={alias}, width={self._width}, height={self._height}, hide axis]")
            for i in self._elements.keys():
                spec = ",\n".join([self._parse_entry(k, v) for k, v in self._overlay_special.get(i, {}).items()]) + "," if i in self._overlay_special else ""
                if i in adds:
                    spec += adds[i]
                spec = spec.strip("\n")
                if self._projection == "polar":
                    lines2.append("\\begin{polaraxis}["+ f"\n at={{({alias}.south west)}},")
                elif self._projection == "smith":
                    lines2.append("\\begin{smithchart}["+ f"\n at={{({alias}.south west)}},")
                if TikzConfig.SCALE_ONLY_AXIS:
                    lines2.append("scale only axis,")
                if i == self._get_overlay():
                    lines2.append(f"{main_ax}{spec}\n]")
                else:
                    lines2.append(f"{aux_ax}{spec}\n]")
                lines2.append(contents[i])
                if self._projection == "polar":
                    lines2.append("\\end{polaraxis}")
                elif self._projection == "smith":
                    lines2.append("\\end{smithchart}")
        else:
            if self._projection == "polar":
                lines.append("\\begin{polaraxis}[")
                if TikzConfig.SCALE_ONLY_AXIS:
                    lines.append("scale only axis,")
            elif self._projection == "smith":
                lines.append("\\begin{smithchart}[")
                if TikzConfig.SCALE_ONLY_AXIS:
                    lines.append("scale only axis,")
            elif TikzConfig.USE_GROUPPLOTS and not single:
                lines.append("\\nextgroupplot[")
            elif not TikzConfig.USE_GROUPPLOTS or (TikzConfig.USE_GROUPPLOTS and single):
                lines.append("\\begin{axis}[")
                if TikzConfig.SCALE_ONLY_AXIS:
                    lines.append("scale only axis,")
            if self._get_overlay() == 0:
                spec = ",\n".join([self._parse_entry(k, v) for k, v in self._overlay_special.get(0, {}).items()]) + "," if 0 in self._overlay_special else ""
                if 0 in adds:
                    spec += adds[0]
                spec = spec.strip("\n")
                if self._secondary_y is not None or any([c is not None for c in self._colorbar.values()]) or self._externs:
                    lines.append(f"{main_ax}{spec}alias={alias}\n]")
                else:
                    lines.append(f"{main_ax}{spec}\n]")
                lines.append(contents[0])
            else:
                spec = ",\n".join([self._parse_entry(k, v) for k, v in self._overlay_special.get(0, {}).items()]) + "," if 0 in self._overlay_special else ""
                if 0 in adds:
                    spec += adds[0]
                spec = spec.strip("\n")
                if len(contents[0]) == 0:
                    lines.append(f"{ax_opt[0]}{spec}alias={alias}\n]".replace("set layers=standard,\n", ""))
                else:
                    lines.append(f"{ax_opt[0]}{spec}alias={alias}\n]")
                lines.append(contents[0])
                for i in self._elements.keys():
                    if i == 0: continue
                    spec = ",\n".join([self._parse_entry(k, v) for k, v in self._overlay_special.get(i, {}).items()]) + "," if i in self._overlay_special else ""
                    if i in adds:
                        spec += adds[i]
                    spec = spec.strip("\n")
                    lines2.append("\\begin{axis}[")
                    if TikzConfig.SCALE_ONLY_AXIS:
                        lines2.append("scale only axis,")
                    if i == self._get_overlay():
                        if len(contents[i]) == 0:
                            lines2.append(f"{main_ax}{spec}at={{({alias}.south west)}}\n]".replace("set layers=standard,\n", ""))
                        else:
                            lines2.append(f"{main_ax}{spec}at={{({alias}.south west)}}\n]")
                        lines2.append(contents[i])
                        lines2 += self._overlay_legend_entries
                        add_l = self._add_legend_entries()
                        if add_l:
                            lines2.append(add_l)
                    else:
                        if len(contents[i]) == 0:
                            lines2.append(f"{aux_ax}{spec}at={{({alias}.south west)}}\n]".replace("set layers=standard,\n", ""))
                        else:
                            lines2.append(f"{aux_ax}{spec}at={{({alias}.south west)}}\n]")
                        lines2.append(contents[i])
                    lines2.append("\\end{axis}")
            if self._projection == "polar":
                lines.append("\\end{polaraxis}")
            elif self._projection == "smith":
                lines.append("\\end{smithchart}")
            elif not TikzConfig.USE_GROUPPLOTS or (TikzConfig.USE_GROUPPLOTS and single):            
                lines.append("\\end{axis}")
            if self._secondary_y is not None:
                ax_opt2 = self._secondary_y._axis_option_string()
                aux_ax2 = ax_opt2[1]
                if len (self._secondary_y._elements) <= 1:
                    main_ax2 = ax_opt2[3]
                else:
                    main_ax2 = ax_opt2[2]
                contents2 = self._secondary_y._content_tex(filename)
                for i in self._secondary_y._elements.keys():
                    lines2.append("\\begin{axis}[")
                    if TikzConfig.SCALE_ONLY_AXIS:
                        lines2.append("scale only axis,")
                    spec = ",\n".join([self._parse_entry(k, v) for k, v in self._secondary_y._overlay_special.get(i, {}).items()]) + "," if i in self._secondary_y._overlay_special else ""
                    spec = spec.strip("\n")
                    if i == sorted(self._secondary_y._elements.keys())[-1]:
                        lines2.append(f"{main_ax2}{spec}\n]")
                    else:
                        if i == 0:
                            lines2.append(f"{ax_opt2[0]}{spec}\n]")
                        else:
                            lines2.append(f"{aux_ax2}{spec}\n]")
                    lines2.append(contents2[i])
                    if i == sorted(self._secondary_y._elements.keys())[-1]:
                        lines2 += self._secondary_y._overlay_legend_entries
                        add_l = self._secondary_y._add_legend_entries()
                        if add_l:
                            lines2.append(add_l)
                    lines2.append("\\end{axis}")
        return lines, lines2

    def set(self, **kwargs):
        defined = {"title": self.set_title, "xlim": self.set_xlim, "xlabel": self.set_xlabel, "xscale": self.set_xscale, "xticklabels": self.set_xticklabels, "xticks": self.set_xticks}
        for attr in defined:
            if attr in kwargs:
                defined[attr](kwargs.pop(attr))

        super().set(**kwargs)

    def set_facecolor(self, color):
        ccode, _ = _tex_color(color, self._style)
        if isinstance(ccode, str):
            self._axis_options["axis background/.style"] = f"{{fill={ccode}}}"
        else:
            r,g,b = ccode
            self._add_col(r,g,b)
            self._axis_options["axis background/.style"] = f"{{fill=c{r:.3f}{g:.3f}{b:.3f}}}".replace(".", "")

    def inset_axes(self, position, relsize=1, sharex=False, sharey=False):
        if not TikzConfig.USE_GROUPPLOTS:
            raise Warning("inset_axes is only available when using groupplots (TikzConfig.USE_GROUPPLOTS).")
        if position not in ["above", "below", "left", "right"]:
            raise ValueError(f"Invalid position: {position}. Must be one of 'above', 'below', 'left', or 'right'.")
        return self._fig._inset(self, position, relsize=relsize, sharex=sharex, sharey=sharey)

    def _num_points(self):
        if self._secondary_y is not None:
            return [e._num_points() for e in self._get_all_elements()] + self._secondary_y._num_points()
        return [e._num_points() for e in self._get_all_elements()]
    
    def _reduce_points(self, limit):
        for e in self._get_all_elements():
            if e._num_points() > 0:
                e._reduce_points(limit)
        if self._secondary_y is not None:
            self._secondary_y._reduce_points(limit)
        
class Secondary(BaseAxes):
    def __init__(self, primary):
        super().__init__()
        self._primary = primary

        self._axis_options["axis y line*"] = "right"
        self._axis_options["axis x line"] = "none"
        self._axis_options["at"] = f"{{({primary._axis_options['alias' if 'alias' in primary._axis_options else 'name']}.south west)}}"
        self._axis_options["anchor"] = "south west"
        self._update_axis_options("y label style", {"at": f"{{({TikzConfig.SEC_YLABEL_LOC[0]},{TikzConfig.SEC_YLABEL_LOC[1]})}}", "rotate": 180})

        self._fig = primary._fig
        self._style = self._fig._style
        self._style_defaults()

    def _style_defaults(self):
        _add_settgs = copy.deepcopy(self._style._get_additional_settings())
        if _add_settgs is not None:
            self._axis_options = _add_settgs | self._axis_options

    def _axis_option_string(self):
        if self._primary._width:
            self._axis_options["width"] = self._primary._width
        if self._primary._height:
            self._axis_options["height"] = self._primary._height
        axis_opt_str: dict[int, str] = {0: "", 1: "", 2: "", 3: ""} # 0 - lower, 1 - any, 2 - top, 3 - single
        if self._axis_args:
            for i in [1,2,3]:
                axis_opt_str[i] += ",\n".join(self._axis_args)
        if self._ext_ymin or self._ext_ymax:
            lower = self._get_range("ymin")
            upper = self._get_range("ymax")
            ym, yM = self._fig._range_setting(lower[0], upper[0], lower[2])
            if self._ext_ymin:
                self._axis_options["ymin"] = self._fig._next_limname("ymin", self._axis_options.get("ymin", ym))
            if self._ext_ymax:
                self._axis_options["ymax"] = self._fig._next_limname("ymax", self._axis_options.get("ymax", yM))
        self._axis_options["xmin"] = self._primary._axis_options["xmin"]
        self._axis_options["xmax"] = self._primary._axis_options["xmax"]
        if "xmode" in self._primary._axis_options:
            self._axis_options["xmode"] = self._primary._axis_options["xmode"]
            if "log basis x" in self._primary._axis_options:
                self._axis_options["log basis x"] = self._primary._axis_options["log basis x"]
        if self._axis_options:
            axis_opt_str[3] = axis_opt_str[2]
            for k in axis_opt_str:
                if axis_opt_str[k] and not axis_opt_str[k].endswith(",\n"):
                    axis_opt_str[k] += ",\n"
            def parse_entry(k,v):
                if isinstance(v, dict):
                    return f"{k}={{" + ",\n".join(f"{kk}={vv}" for kk, vv in v.items()) + "}"
                else:
                    return f"{k}={v}"
            for k, v in self._axis_options.items():
                entry = parse_entry(k,v)
                axis_opt_str[3] += entry + ",\n"
                to_back = ["grid"]
                if any(q in k for q in to_back):
                    axis_opt_str[0] += entry + ",\n"
                else:
                    axis_opt_str[2] += entry + ",\n"
                if k in ["xmin", "xmax", "ymin", "ymax", "xmode", "ymode", "log basis x", "log basis y", "width", "height", "at", "axis y line*", "axis x line", "anchor"]:
                    axis_opt_str[0] += entry + ",\n"
                    axis_opt_str[1] += entry + ",\n"
        axis_opt_str[0] += "axis line style={draw=none},\n tick style={draw=none},\n minor tick style={draw=none},\n xticklabels={},\n yticklabels={},\n"
        for k in axis_opt_str:
            axis_opt_str[k] = axis_opt_str[k].removesuffix(",,\n").strip("\n")
        axis_opt_str[1] = "hide axis,\n" + axis_opt_str[1]
        return axis_opt_str
    
    def _padding(self):
        return TikzConfig.SEC_Y_PADDING + TikzConfig.YTICK_PADDING * self._yticks + TikzConfig.SEC_Y_LABEL_PADDING * ("ylabel" in self._axis_options)
    
    def _get_defcol(self, index = 0):
        return self._primary._get_defcol(index)
    
    def _get_index(self):
        return self._primary._get_index()

    def _num_points(self):
        return [e._num_points() for e in self._get_all_elements()]
    
    def _reduce_points(self, limit):
        for e in self._get_all_elements():
            if e._num_points() > 0:
                e._reduce_points(limit)
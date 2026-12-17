import itertools
from typing import Any, Iterable, Sequence

import numpy as np
from pathlib import Path

from tikzplot.styles import Styles

from .config import TikzConfig
from .state import next_export_num, main_name
from .colors import _tex_color
from .latex_special import tex_text

class BaseGraph:
    _COLOR_MAP = {'b':'blue', 'g':'teal', 'r':'red', 'c':'cyan', 'm':'magenta', 'y':'yellow', 'k':'black', 'w':'white'}
    _LINE_MAP = {"--": "dashed", ":": "dotted", "-.": "dashdotted", "-":"solid"}
    _MARKER_MAP = {'o':'*', ".": "*", 's':'square*', '^':'triangle', 'v':'triangle*', 'd':'diamond', 'D':'diamond*', '+':'+', 'x':'x', '*':'star', "_": "-", "|": "|", "p": "pentagon*"}
    _HATCH_MAP = {"-": {"Lines": {"angle": 0}}, "|": {"Lines": {"angle": 90}}, "+": {"Hatch": {}}, "x": {"Hatch": {"angle": 45}}, "/": {"Lines": {"angle": 45}}, "\\": {"Lines": {"angle": 135}}, ".": {"Dots": {"angle": 45}}, "*": {"Stars": {"angle": 45}}}

    _settings: dict[str, Any]
    _style: dict[str, Any]
    _style_str: str | None
    _x: np.ndarray | Any
    _y: np.ndarray
    _p_dict: dict[int, str]
    _st_dict: dict[str, str]
    def __init__(self):
        self._axes = None
        self._classic = False
        self._style = {}
        self._label = None
        self._settings = {}

        self._sizes = None

        self._opacity = 1
        self._path_name = None
        self._has_color = False
        self._style_str = None

        self._errorbar_style = {}

    def _normalize_error(self, err, n):
        if err is None:
            return None, False
        if isinstance(err, (int, float)):
            return np.asarray([err] * n), False
        if len(err) == n:
            if hasattr(err[0], "__len__") and len(err[0]) == 2:
                return np.asarray(err), True
            return np.asarray(err), False
        if isinstance(err, (list, tuple)) and len(err) == 2:
            if len(err[0]) == n and len(err[1]) == n:
                return np.asarray(err).T, True
            else:
                return np.vstack([np.asarray([err[0]] * n), np.asarray([err[1]] * n)]).T, True
        raise ValueError("Invalid errorbar specification")
    
    def _style_string(self):
        if self._style_str != None:
            return self._style_str
        assert self._axes is not None
        opts = {}
        cmap = None
        def match_ls(input):
            if input in self._LINE_MAP.keys():
                return self._LINE_MAP[input]
            if input in self._LINE_MAP.values():
                return input
            print(f"Unrecognized linestyle {input}")
            return None
        
        def match_mark(input):
            if input in self._MARKER_MAP.keys():
                return self._MARKER_MAP[input]
            if input in self._MARKER_MAP.values():
                return input
            print(f"Unrecognized marker {input}")
            return None
        
        def match_color(input) -> tuple[str, float|int]:
            if self._axes is None:
                st = Styles()
            else:
                st = self._axes._style
            ccode, op = _tex_color(input, style=st)
            if isinstance(op, bool):
                op = 1
            if isinstance(ccode, str):
                return ccode, op
            if ccode is None:
                return "none", op
            r,g,b=ccode
            assert self._axes is not None
            self._axes._add_col(r,g,b)
            return f"c{r:.3f}{g:.3f}{b:.3f}".replace(".", ""), op

        if "boxplot prepared" in self._settings or "boxplot" in self._settings or "contour prepared" in self._settings or "matrix plot" in self._settings or "matrix plot*" in self._settings:
            self._has_color = True
        
        if "scatter" in self._settings:
            if "cmap" in self._style:
                cmap = self._style["cmap"]
                self._has_color = True

        if "fmt" in self._style:
            fmt = self._style["fmt"]
            col = list(set(self._COLOR_MAP.keys()) & set(fmt))
            if col:
                opts["color"] = self._COLOR_MAP[col[0]]
                fmt = fmt.replace(col[0], "")
                self._has_color = True
            mark = list(set(self._MARKER_MAP.keys()) & set(fmt))
            if mark:
                opts["mark"] = self._MARKER_MAP[mark[0]]
                fmt = fmt.replace(mark[0], "")
            ls = None
            if fmt and fmt[0] not in self._MARKER_MAP.keys():
                ls = match_ls(fmt)
            if ls:
                opts[ls] = None

        if "c" in self._style or "color" in self._style:
            if "color" in self._style and isinstance(self._style["color"], bool) and self._style["color"] == True:
                self._has_color = True 
            elif "scatter" in self._settings:
                if self._colors is not None:
                    if not isinstance(self._colors[0], (int, float)):
                        self._colors = [match_color(p)[0] for p in self._colors]
                        self._has_color = True
                elif self._sizes is not None:
                    c = self._style.get("c", self._style.get("color"))
                    sel_col, self._opacity = match_color(c)
                    if sel_col:
                        self._colors = [sel_col] * len(self._x)
            else:
                c = self._style.get("c", self._style.get("color"))
                sel_col, self._opacity = match_color(c)
                if sel_col:
                    self._has_color = True
                    if "axhspan" in self._settings or "axvspan" in self._settings:
                        opts["fill"] = f"{{{sel_col}}}"
                    else:
                        opts["color"] = f"{{{sel_col}}}"

        if "ls" in self._style or "linestyle" in self._style:
            ls = self._style.get("ls", self._style.get("linestyle"))
            if ls == "" or ls == "none":
                opts["only marks"] = None
            else:
                sel_ls = match_ls(ls)
                if sel_ls:
                    opts[sel_ls] = None
        if "lw" in self._style or "linewidth" in self._style:
            lw = self._style.get("lw", self._style.get("linewidth"))
            opts["line width"] = f"{lw}pt"
        else:
            if hasattr(self, "_x") and self._axes._style._get_line_width() is not None:
                opts["line width"] = f"{self._axes._style._get_line_width()}pt"
        if "marker" in self._style:
            sel_mark = match_mark(self._style['marker'])
            if sel_mark:
                opts["mark"] = sel_mark
        if "ms" in self._style or "markersize" in self._style:
            ms = self._style.get("ms", self._style.get("markersize"))
            if not ("scatter" in self._settings and self._sizes is not None):
                opts["mark size"] = f"{ms}pt"
        if "markerfmt" in self._style:
            fmt = self._style["markerfmt"]
            col = list(set(self._COLOR_MAP.keys()) & set(fmt))
            if col:
                opts["mark options"] = f"{{{self._COLOR_MAP[col[0]]}}}"
                fmt = fmt.replace(col[0], "")
                self._has_color = True
            mark = list(set(self._MARKER_MAP.keys()) & set(fmt))
            if mark:
                opts["mark"] = self._MARKER_MAP[mark[0]]
                fmt = fmt.replace(mark[0], "")
        if "label" in self._style:
            self._label = self._style["label"]


        if "onlayer" in self._style:
            opts["on layer"] = self._style['onlayer']

        if "facecolor" in self._style:
            sel_col, fop = match_color(self._style['facecolor'])
            if sel_col:
                opts["fill"] = f"{{{sel_col}}}"
                opts["fill opacity"] = fop
                self._has_color = True

        if "hatch" in self._style:
            self._axes._fig._add_required_package("\\usetikzlibrary{patterns.meta}")
            def match_hatch(input):
                chars = list(input)
                hatches = []
                while chars:
                    if chars[0] in self._HATCH_MAP.keys():
                        hatches.append(self._HATCH_MAP[chars[0]])
                        chars.pop(0)
                    elif len(chars) > 1 and chars[0] + chars[1] in self._HATCH_MAP.keys():
                        hatches.append(self._HATCH_MAP[chars[0] + chars[1]])
                        chars.pop(0)
                        chars.pop(0)
                    else:
                        raise ValueError(f"Unrecognized hatch pattern {input}")
                return hatches
            hatch = match_hatch(self._style["hatch"])
            hatch_args = {}
            hatch_color = match_color(self._style.get("hatch_color", "black")[0])[0]
            if "hatch_linewidth" in self._style:
                hatch_args["line width"] = f"{self._style['hatch_linewidth']}pt"
            if "hatch_distance" in self._style:
                hatch_args["distance"] = f"{self._style['hatch_distance']}"
            opts["postaction"] = []
            types = [list(h.keys())[0] for h in hatch]
            duplicated_hatchs = set(k for k in types if types.count(k) > 1)
            dhs = duplicated_hatchs.copy()
            hatch = [h for h in hatch if list(h.keys())[0] not in duplicated_hatchs or duplicated_hatchs.remove(list(h.keys())[0])]
            for i in range(len(hatch)):  
                h = hatch[i]
                h_type = list(h.keys())[0]
                h_args = {"distance": 3.0} | h[h_type] | hatch_args
                if h_type in dhs:
                    h_args["distance"] = f"{h_args.get('distance', 3.0)/2}"
                if h_type in ["Dots", "Stars", "Hatch"]:
                    if h_type in ["Dots", "Stars"] and "line width" in h_args:
                        h_args["radius"] = f"{h_args.pop('line width')}"
                    if h_args.get("angle", 0) != 0:
                        h_args["xshift"] = f"{0.5 * float(h_args.get('distance', 0)) / np.sin(np.radians(h_args.get('angle', 0)))}"
                    else:
                        h_args["yshift"] = f"{0.5 * float(h_args.get('distance', 0)) / np.cos(np.radians(h_args.get('angle', 0)))}"
                opts["postaction"].append(f"pattern={{{h_type}[{', '.join(f'{k}={v}' for k,v in h_args.items())}]}}, pattern color={hatch_color}")

        if "ecolor" in self._style:
            sel_col, dop = match_color(self._style['ecolor'])
            if sel_col:
                self._errorbar_style["color"] = f"{{{sel_col}}}"
                opts["draw opacity"] = dop
        if "elinewidth" in self._style:
            self._errorbar_style["line width"] = f"{self._style['elinewidth']}pt"
        if "capsize" in self._style:
            self._errorbar_style["mark size"] = f"{self._style['capsize']}pt"
        if "elinestyle" in self._style:
            sel_ls = match_ls(self._style['elinestyle'])
            if sel_ls:
                self._errorbar_style[sel_ls] = None

        if "alpha" in self._style:
            self._opacity = self._style["alpha"]
            if "fill opacity" in opts:
                opts["fill opacity"] = self._opacity
            if "draw opacity" in opts:
                opts["draw opacity"] = self._opacity            

        if opts.get("fill opacity", 1) < 1:
            opts.pop("fill opacity")
        if opts.get("draw opacity", 1) < 1:
            opts.pop("draw opacity")
        if self._opacity < 1:
            if "fill opacity" in opts:
                opts["draw opacity"] = self._opacity
            elif "draw opacity" in opts:
                opts["fill opacity"] = self._opacity
            else:
                opts["opacity"] = self._opacity
        if not self._has_color and self._classic and self._opacity > 0:
            opts["color"] = f"{{{match_color(f'C{self._axes._get_defcol()}')[0]}}}"

        if self._classic:
            if isinstance(self, Graph) and (self._xerr is not None or self._yerr is not None) or (isinstance(self, Graph3) and self._zerr is not None):
                opts["error bars/.cd"] = None
                if self._xerr is not None:
                    opts["x dir"] = "both"
                    opts["x explicit"] = None
                if self._yerr is not None:
                    opts["y dir"] = "both"
                    opts["y explicit"] = None
                if self._errorbar_style:
                    opts["error bar style"] = self._errorbar_style
                if isinstance(self, Graph3) and self._zerr is not None:
                    opts["z dir"] = "both"
                    opts["z explicit"] = None
        if self._classic:
            opts = self._settings | opts
            if self._path_name:
                opts["name path"] = self._path_name
            _SKIP_KWARGS = ["dx", "dy", "dz"]
            opts = {k:v for k,v in opts.items() if k not in _SKIP_KWARGS}
        if "scatter" in self._settings and (self._colors is not None or self._sizes is not None):
            if self._sizes is not None:
                    if self._p_dict:
                        opts["visualization depends on"] = "\\thisrow{size} \\as \\perpointsize"
                    else:
                        opts["visualization depends on"] = "\\thisrow{size} \\as \\perpointsize,\n scatter/@pre marker code/.append code={ \\pgfplotsset{mark size=\\perpointsize}},"
            if "cmap" in self._style:
                opts["scatter src"] = "explicit"
            else:
                last = 0
                for i in range(len(self._x)):
                    st = ""
                    if self._colors is not None:
                        if self._sizes is None:
                            st = f"color={{{self._colors[i]}}},"
                        else:
                            st = f"color={{{self._colors[i]}}},/tikz/mark size=\\perpointsize,"
                    if st not in self._st_dict:
                        self._st_dict[st] = "s" + str(last+1)
                        last += 1
                    self._p_dict[i] = self._st_dict[st]
                opts["point meta"] = "explicit symbolic"
                opts["scatter/classes"] = f"{{\n" + ',\n'.join(f"{v}={{{k}}}" for k,v in self._st_dict.items()) + "\n}"
        if "quiver" in self._settings:
            opts["-stealth"] = None
        self._style_str = ""
        for o in opts:
            if opts[o] is None:
                self._style_str += f"{o},\n"
            elif isinstance(opts[o], list):
                for q in opts[o]:
                    self._style_str += f"{o}={{{q}}},\n"
            elif isinstance(opts[o], dict):
                if opts[o] != {}:
                    self._style_str += f"{o}={{{',\n'.join(f'{k}={v}' if v is not None else f'{k}' for k,v in opts[o].items())}}},\n"
            else:
                self._style_str += f"{o}={opts[o]},\n"
        self._style_str.removesuffix(",\n")
        return self._style_str
    
    def _save_data(self, points, filename):
        path = Path(filename)
        file_number = next_export_num()
        current = path.parent
        dir = current / TikzConfig.DATAPOINTS_DIR
        dir.mkdir(parents=True, exist_ok=True)
        file_name = dir / f"{str(path.stem)}_{file_number}.dat"
        if not TikzConfig.UPDATE_STYLE_ONLY:
            with file_name.open("w", encoding="utf-8") as f:
                f.write(points)
        return str(Path(TikzConfig.DATAPOINTS_DIR) / f"{str(path.stem)}_{file_number}.dat")
    
    def _try_set_pname(self, pname):
        if self._path_name:
            return self._path_name
        self._path_name = pname
        return pname
    
    def _num_points(self):
        if "contour prepared" in self._settings or "streamplot" in self._settings:
            assert isinstance(self._x, dict)
            n = 0
            for z in self._x.keys():
                for g in self._x[z]:
                    n += len(g)
            return n
        if self._classic:
            return len(self._x)
        return 0
    
    def _set_label(self, lab):
        self._style["label"] = lab

class Single(BaseGraph):
    def __init__(self, axes, datapoints, settings={}, path_name=None, **style):
        super().__init__()
        self._axes = axes
        self._x: Sequence[float] | np.ndarray | dict = datapoints
        self._classic = True
        self._special = ""
        self._style = {}
        self._meta = False
        self._endnotes = ""
        for s in style:
            if s.startswith("_"):
                if s == "_endnotes":
                    self._endnotes = style[s]
            else:
                self._style[s] = style[s]
        if settings != {}:
            self._settings = settings
        if "streamplot" in self._settings:
            try:
                if len(self._x[0][0][0]) == 3:
                    self._meta = True
            except: pass

    def _header(self):
        if "boxplot prepared" in self._settings or "boxplot" in self._settings:
            return "y"
        if "contour prepared" in self._settings:
            return ""
        if "streamplot" in self._settings:
            if self._meta:
                return "x y meta"
            return "x y"

    def _rows(self):
        rows = []
        if "contour prepared" in self._settings or "streamplot" in self._settings:
            assert isinstance(self._x, dict)
            for z in self._x.keys():
                for i in range(len(self._x[z])):
                    for l in self._x[z][i]:
                        x, y = l[0], l[1]
                        if "contour prepared" in self._settings:
                            rows.append(f"{x} {y} {z}")
                        elif "streamplot" in self._settings:
                            if self._meta:
                                rows.append(f"{x} {y} {l[2]}")
                            else:
                                rows.append(f"{x} {y}")
                    rows.append("")
            rows.pop()
            return "\n".join(rows)
        for i in range(len(self._x)):
            line = [self._x[i]]
            rows.append(" ".join(str(v) for v in line))
        return "\n".join(rows)

    def _to_tex(self, filename, label_opts=None):
        style = self._style_string().removesuffix(",\n")
        if self._classic:
            if len(self._x) == 0:
                if self._label and (self._axes._legend_on or self._axes._overlay_legend):
                    if label_opts:
                        l = f"\\addlegendentry[{label_opts}]{{{tex_text(self._label)}}}"
                    else:
                        l = f"\\addlegendentry{{{tex_text(self._label)}}}"
                    if self._axes._legend_on:
                        return f"\\addplot [{style}] coordinates {{}}{self._endnotes};{l}"
                    self._axes._add_overlay_legend_entry(f"\\addlegendimage{{{style.replace('\n', ' ')}}}{l}")
                    return f"\\addplot [forget plot,\n{style}] coordinates {{}}{self._endnotes};"
                return f"\\addplot [forget plot,\n{style}] coordinates {{}}{self._endnotes};"
            header = self._header()
            rows = self._rows()
            table_opts = ""
            if "boxplot prepared" in self._settings or "boxplot" in self._settings:
                table_opts = "y index=0"
            if "streamplot" in self._settings:
                if self._meta:
                    table_opts = "x=x, y=y, meta=meta"
                else:
                    table_opts = "x=x, y=y"
            datapoints = f"{header}\n{rows}\n"
            if TikzConfig.SAVE_DATAPOINTS:
                datapoints = self._save_data(datapoints, filename)
            if not TikzConfig.SAVE_DATAPOINTS or (TikzConfig.SAVE_DATAPOINTS and not TikzConfig.UPDATE_STYLE_ONLY):
                if self._label and (self._axes._legend_on or self._axes._overlay_legend):
                    if label_opts:
                        l = f"\\addlegendentry[{label_opts}]{{{tex_text(self._label)}}}"
                    else:
                        l = f"\\addlegendentry{{{tex_text(self._label)}}}"
                    if self._axes._legend_on:
                        return f"\\addplot [{style}] table [{table_opts}] {{{datapoints}}}{self._endnotes};{l}"
                    self._axes._add_overlay_legend_entry(f"\\addlegendimage{{{style.replace('\n', ' ')}}}{l}")
                    return f"\\addplot [forget plot,\n{style}] table [{table_opts}] {{{datapoints}}}{self._endnotes};"
                return f"\\addplot [forget plot,\n{style}] table [{table_opts}] {{{datapoints}}}{self._endnotes};"
            return ""
        elif TikzConfig.SAVE_DATAPOINTS or not (TikzConfig.SAVE_DATAPOINTS and not TikzConfig.UPDATE_STYLE_ONLY):
            if self._label and self._axes._legend_on:
                if label_opts:
                    return f"\\addplot [{style}] {self._special}{self._endnotes};\\addlegendentry[{label_opts}]{{{tex_text(self._label)}}}"
                return f"\\addplot [{style}] {self._special}{self._endnotes};\\addlegendentry{{{tex_text(self._label)}}}"
            return f"\\addplot [forget plot,\n{style}] {self._special}{self._endnotes};"
        else:
            return ""

    def _data_range(self):
        if "boxplot prepared" in self._settings or "boxplot" in self._settings:
            assert isinstance(self._x, np.ndarray)
            orient = self._settings.get("draw direction", "y")
            w = self._settings.get("box extend", 0.8)
            q = self._settings.get("draw position", 0)
            data = self._x
            if "boxplot" in self._settings or "boxplot prepared" in self._settings:
                adds = self._settings.get("boxplot", self._settings.get("boxplot prepared", {}))
                for k in ["lower whisker", "upper whisker", "lower quartile", "upper quartile", "average", "median"]:
                    if k in adds and adds[k] is not None:
                        data = np.append(data, adds[k])
            if orient == "y":
                return q - w/2, q + w/2, min(data), max(data)
            else:
                return min(data), max(data), q - w/2, q + w/2
        if "contour prepared" in self._settings or "streamplot" in self._settings:
            assert isinstance(self._x, dict)
            xvals = []
            yvals = []
            for z in self._x.keys():
                for l in list(itertools.chain.from_iterable(self._x[z])):
                    xvals.append(l[0])
                    yvals.append(l[1])
            if xvals and yvals:
                return min(xvals), max(xvals), min(yvals), max(yvals)
        return None, None, None, None

    def _get_erange(self, which):
        if "boxplot prepared" in self._settings or "boxplot" in self._settings or "contour prepared" in self._settings or "streamplot" in self._settings:
            ind_table = ["xmin", "xmax", "ymin", "ymax"]
            i = ind_table.index(which)
            return self._data_range()[i]
        return None

    def _filter(self, which, value):
        if "contour prepared" in self._settings or "streamplot" in self._settings:
            assert isinstance(self._x, dict)
            new_x = {}
            for z in self._x.keys():
                group = []
                for g in self._x[z]:
                    g = np.asarray(g)
                    if which[0] == "x":
                        q = np.asarray([p[0] for p in g])
                    else: # y
                        q = np.asarray([p[1] for p in g])
                    if which[1:] == "min":
                        mask = q >= value
                        idx_keep = np.where(q < value)[0]
                        if len(idx_keep) > 0:
                            idx_keep = idx_keep[-1]
                    else: # max
                        mask = q <= value
                        idx_keep = np.where(q > value)[0]
                        if len(idx_keep) > 0:
                            idx_keep = idx_keep[0]
                    mask[idx_keep] = True
                    group.append(g[mask])
                new_x[z] = group
            self._x = new_x

    def _check_equal(self, x):
        if "contour prepared" in self._settings or "streamplot" in self._settings:
            return False
        if self._classic:
            return np.all(self._x == x)

    def _get_points(self):
        if "contour prepared" in self._settings or "streamplot" in self._settings:
            assert isinstance(self._x, dict)
            x = []
            y = []
            for z in self._x.keys():
                for l in self._x[z]:
                    xx, yy = l[:,0], l[:,1]
                    x.append(xx)
                    y.append(yy)
            return np.asarray(x), np.asarray(y)
        if self._classic:
            return self._x
        return None

    def _reduce_points(self, limit):
        if "contour prepared" in self._settings or "streamplot" in self._settings:
            xm, xmode, xbase = self._axes._get_limit("xmin")
            xM, _, _ = self._axes._get_limit("xmax")
            ym, ymode, ybase = self._axes._get_limit("ymin")
            yM, _, _ = self._axes._get_limit("ymax")
            if xm == None: xm = self._get_erange("xmin")
            if xM == None: xM = self._get_erange("xmax")
            if ym == None: ym = self._get_erange("ymin")
            if yM == None: yM = self._get_erange("ymax")
            assert xm != None and xM != None and ym != None and yM != None
            assert isinstance(self._x, dict)
            counts = list(itertools.chain.from_iterable([[len(l) for l in self._x[z]] for z in self._x.keys()]))
            counts = sorted(counts, reverse=True)
            margin = max(counts)
            if sum(counts) > limit:
                lo, hi = 0, max(counts)
                while lo < hi:
                    mid = (lo + hi + 1) // 2
                    if sum(min(c, mid) for c in counts) <= limit:
                        lo = mid
                    else:
                        hi = mid - 1
                margin = lo
            for z in self._x.keys():
                group = []
                for g in self._x[z]:
                    g = np.asarray(g)
                    if len(g) > margin:
                        if TikzConfig.REDUCE_METHOD == 0:
                            idx_keep = np.linspace(0, len(g)-1, margin, dtype=int)
                            g = g[idx_keep]
                        elif TikzConfig.REDUCE_METHOD in [1,2]:

                            xs, ys = g[:,0], g[:,1]
                            if xmode == "log":
                                fac = xM / xm
                                if fac > 0: fac = np.log(fac) / np.log(xbase)
                                else: fac = 1
                                vis_x = np.log(xs) / fac
                            else:
                                fac = xM - xm
                                if fac == 0: fac = 1
                                vis_x = xs / fac
                            if ymode == "log":
                                fac = yM / ym
                                if fac > 0: fac = np.log(fac) / np.log(ybase)
                                else: fac = 1
                                vis_y = np.log(ys) / fac
                            else:
                                fac = yM - ym
                                if fac == 0: fac = 1
                                vis_y = ys / fac
                            while len(g) > margin:
                                if TikzConfig.REDUCE_METHOD == 1:
                                    dx1 = vis_x[1:-1] - vis_x[:-2]
                                    dy1 = vis_y[1:-1] - vis_y[:-2]
                                    dx2 = vis_x[2:] - vis_x[1:-1]
                                    dy2 = vis_y[2:] - vis_y[1:-1]
                                    crit = np.hypot(dx1, dy1) + np.hypot(dx2, dy2)
                                else: #TikzConfig.REDUCE_METHOD == 2:
                                    x0, x1, x2 = vis_x[:-2], vis_x[1:-1], vis_x[2:]
                                    y0, y1, y2 = vis_y[:-2], vis_y[1:-1], vis_y[2:]
                                    crit = np.abs((x1 - x0)*(y2 - y0) - (y1 - y0)*(x2 - x0))
                                idx_remove = np.argmin(crit)+1
                                if idx_remove == len(crit): idx_remove -= 1
                                mask = np.ones(len(g), dtype=bool)
                                mask[idx_remove] = False
                                g = g[mask]
                                vis_x = vis_x[mask]
                                vis_y = vis_y[mask]
                    group.append(g)
                self._x[z] = group

class Graph(BaseGraph):
    def __init__(self, axes, coordinates, settings={}, xerr=None, yerr=None, path_name=None, **style):
        super().__init__()
        self._axes = axes
        #self._classic = False
        self._range_with_error = False
        self._style = {}
        self._endnotes = ""
        for s in style:
            if s.startswith("_"):
                if s == "_endnotes":
                    self._endnotes = style[s]
            else:
                self._style[s] = style[s]
        if settings != {} and settings is not None:
            self._settings = settings
        if "scatter" in self._settings:
            self._st_dict = {}
            self._p_dict = {}
            self._colors = None
        if "quiver" in self._settings:
            self._u = self._style.pop("u", None)
            self._v = self._style.pop("v", None)
            self._c = None
            if "cmap" in self._style and "C" in self._style:
                self._has_color = True
                self._c = self._style.pop("C", None)
        if "axvline" in self._settings or "axhline" in self._settings or "axvspan" in self._settings or "axhspan" in self._settings:
            self._x, self._y=coordinates
        elif isinstance(coordinates, tuple):
            self._classic = True
            x,y=coordinates
            if not isinstance(x, Iterable):
                x = [x]
            if not isinstance(y, Iterable):
                y = [y]
            self._x = np.asarray(x)
            self._y = np.asarray(y)
            self._meta = self._settings.pop("meta", None)
            mask = np.isfinite(self._x) & np.isfinite(self._y)
            n0 = len(self._x)
            try:
                self._x = self._x[mask]
            except:
                self._x = self._x[mask[0]]
            try:
                self._y = self._y[mask]
            except:
                self._y = self._y[mask[0]]
            n = len(self._x)
            if n == 0:
                self._axes._remove_graph(self)
            self._xerr, self._x_asym = self._normalize_error(xerr, n)
            self._yerr, self._y_asym = self._normalize_error(yerr, n)
            if self._xerr is not None:
                self._xerr = np.asarray(self._xerr)[mask]

            if self._yerr is not None:
                self._yerr = np.asarray(self._yerr)[mask]

            if "scatter" in self._settings:
                c = self._style.get("c", self._style.get("color", None))
                if c is not None:
                    try:
                        if len(c) == n0:
                            self._colors = np.asarray(c)[mask]
                    except: pass
                s = self._style.get("ms", self._style.get("markersize", None))
                if s is not None:
                    try:
                        if len(s) == n0:
                            self._sizes = np.asarray(s)[mask]
                    except: pass
                if self._colors is None and self._sizes is None:
                    self._settings.pop("scatter")
        else:
            self._special = coordinates
        self._label = None
        if self._settings == None: self._settings = {}

        self._opacity = 1
        self._path_name = path_name
        if self._settings.get("fill"):
            self._has_color = True
        else:
            self._has_color = False
        self._style_str = None

    def _header(self):
        cols = ["x", "y"]
        if self._xerr is not None:
            if self._x_asym:
                cols += ["xerrminus", "xerrplus"]
            else:
                cols.append("xerror")
        if self._yerr is not None:
            if self._y_asym:
                cols += ["yerrminus", "yerrplus"]
            else:
                cols.append("yerror")
        if "scatter" in self._settings:
            if "cmap" in self._style:
                cols.append("color")
            else:
                if self._p_dict:
                    cols.append("label")                
            if self._sizes is not None:
                    cols.append("size")
        elif "quiver" in self._settings:
            cols += ["u", "v"]
            if self._c is not None:
                cols.append("c")
        elif self._meta is not None:
            cols.append("meta")
        return " ".join(cols)

    def _rows(self):    
        rows = []
        for i in range(len(self._x)):
            line = [self._x[i], self._y[i]]
            if self._xerr is not None:
                if self._x_asym:
                    line += list(self._xerr[i])
                else:
                    line.append(self._xerr[i])
            if self._yerr is not None:
                if self._y_asym:
                    line += list(self._yerr[i])
                else:
                    line.append(self._yerr[i])
            if "scatter" in self._settings:
                if "cmap" in self._style and self._colors is not None:
                    line.append(self._colors[i])
                else:
                    if self._p_dict:
                        line.append(self._p_dict[i])
                if self._sizes is not None:
                    line.append(f"{self._sizes[i]:.9f} pt")
            elif "quiver" in self._settings:
                line.append(self._u[i])
                line.append(self._v[i])
                if self._c is not None:
                    line.append(self._c[i])
            elif self._meta is not None:
                line.append(str(self._meta[i]))
            rows.append(" ".join(str(v) for v in line))
        return "\n".join(rows)
    
    def _to_tex(self, filename, label_opts=None):
        style = self._style_string().removesuffix(",\n")

        def rel_coor(which, m, M, v):
            if isinstance(m, str) or isinstance(M, str):
                return m, M
            if self._axes._axis_options.get(f"{which}mode") == "log":
                r = M/m
                lower = m * r**v[0]
                upper = m * r**v[1]
            else:
                d = M - m
                lower = m + v[0] * d
                upper = m + v[1] * d
            return lower, upper

        if "axvline" in self._settings:
            ym, yM = self._axes._axis_options["ymin"], self._axes._axis_options["ymax"]
            ym = self._axes._fig._get_limname("ymin", ym)
            yM = self._axes._fig._get_limname("ymax", yM)
            lower, upper = rel_coor("y", ym, yM, self._y)
            self._special = f"coordinates {{({self._x}, {lower}) ({self._x}, {upper})}}"

        if "axhline" in self._settings:
            xm, xM = self._axes._axis_options["xmin"], self._axes._axis_options["xmax"]
            xm = self._axes._fig._get_limname("xmin", xm)
            xM = self._axes._fig._get_limname("xmax", xM)
            lower, upper = rel_coor("x", xm, xM, self._x)
            self._special = f"coordinates {{({lower}, {self._y}) ({upper}, {self._y})}}"

        if "axvspan" in self._settings:
            ym, yM = self._axes._axis_options["ymin"], self._axes._axis_options["ymax"]
            ym = self._axes._fig._get_limname("ymin", ym)
            yM = self._axes._fig._get_limname("ymax", yM)
            lower, upper = rel_coor("y", ym, yM, self._y)
            rect = f"\\fill[{style}] (axis cs:{self._x[0]}, {lower}) rectangle (axis cs:{self._x[1]}, {upper});"
            if self._label and (self._axes._legend_on or self._axes._overlay_legend):
                if label_opts:
                    l = f"\\addlegendimage{{area legend, {style.replace('\n', ' ')}}}\\addlegendentry[{label_opts}]{{{tex_text(self._label)}}}"
                else:
                    l = f"\\addlegendimage{{area legend, {style.replace('\n', ' ')}}}\\addlegendentry{{{tex_text(self._label)}}}"
                if self._axes._legend_on:
                    rect += l
                else:
                    self._axes._add_overlay_legend_entry(l)
            if TikzConfig.USE_GROUPPLOTS:
                return f"\\begin{{pgfonlayer}}{{axis background}}{rect}\\end{{pgfonlayer}}"
            return rect
        
        if "axhspan" in self._settings:
            xm, xM = self._axes._axis_options["xmin"], self._axes._axis_options["xmax"]
            xm = self._axes._fig._get_limname("xmin", xm)
            xM = self._axes._fig._get_limname("xmax", xM)
            lower, upper = rel_coor("x", xm, xM, self._x)
            rect = f"\\fill[{style}] (axis cs:{lower}, {self._y[0]}) rectangle (axis cs:{upper}, {self._y[1]});"
            if self._label and (self._axes._legend_on or self._axes._overlay_legend):
                if label_opts:
                    l = f"\\addlegendimage{{area legend, {style.replace('\n', ' ')}}}\\addlegendentry[{label_opts}]{{{tex_text(self._label)}}}"
                else:
                    l = f"\\addlegendimage{{area legend, {style.replace('\n', ' ')}}}\\addlegendentry{{{tex_text(self._label)}}}"
                if self._axes._legend_on:
                    rect += l
                else:
                    self._axes._add_overlay_legend_entry(l)
            if TikzConfig.USE_GROUPPLOTS:
                return f"\\begin{{pgfonlayer}}{{axis background}}{rect}\\end{{pgfonlayer}}"
            return rect
        
        if self._classic:
            header = self._header()
            rows = self._rows()
            if "xbar" in self._settings or "xbar interval" in self._settings:
                table_opts = "x=y,y=x"
            else:
                table_opts = "x=x,y=y"
            if self._xerr is not None:
                if self._x_asym:
                    table_opts += ",x error plus=xerrplus,x error minus=xerrminus"
                else:
                    table_opts += ",x error=xerror"
            if self._yerr is not None:
                if self._y_asym:
                    table_opts += ",y error plus=yerrplus,y error minus=yerrminus"
                else:
                    table_opts += ",y error=yerror"
            if "scatter" in self._settings:
                if "cmap" in self._style:
                    table_opts += ",meta=color"
                elif self._p_dict:
                    table_opts += ",meta=label"
            elif self._meta is not None:
                table_opts += ",meta=meta"
            datapoints = f"{header}\n{rows}\n"
            if TikzConfig.SAVE_DATAPOINTS:
                datapoints = self._save_data(datapoints, filename)
            if not TikzConfig.SAVE_DATAPOINTS or (TikzConfig.SAVE_DATAPOINTS and not TikzConfig.UPDATE_DATA_ONLY):
                if self._label and (self._axes._legend_on or self._axes._overlay_legend):
                    if label_opts:
                        l = f"\\addlegendentry[{label_opts}]{{{tex_text(self._label)}}}"
                    else:
                        l = f"\\addlegendentry{{{tex_text(self._label)}}}"
                    if self._axes._legend_on:
                        return f"\\addplot [{style}] table [{table_opts}] {{{datapoints}}}{self._endnotes};{l}"
                    self._axes._add_overlay_legend_entry(f"\\addlegendimage{{{style.replace('\n', ' ')}}}{l}")
                    return f"\\addplot [forget plot,\n{style}] table [{table_opts}] {{{datapoints}}}{self._endnotes};"
                return f"\\addplot [forget plot,\n{style}] table [{table_opts}] {{{datapoints}}}{self._endnotes};"
            return ""
        elif TikzConfig.SAVE_DATAPOINTS or not (TikzConfig.SAVE_DATAPOINTS and not TikzConfig.UPDATE_STYLE_ONLY):
            if self._label and (self._axes._legend_on or self._axes._overlay_legend):
                if label_opts:
                    l = f"\\addlegendentry[{label_opts}]{{{tex_text(self._label)}}}"
                else:
                    l = f"\\addlegendentry{{{tex_text(self._label)}}}"
                if self._axes._legend_on:
                    return f"\\addplot [{style}] {self._special}{self._endnotes};{l}"
                self._axes._add_overlay_legend_entry(f"\\addlegendimage{{{style.replace('\n', ' ')}}}{l}")
                return f"\\addplot [forget plot,\n{style}] {self._special}{self._endnotes};"
            return f"\\addplot [forget plot,\n{style}] {self._special}{self._endnotes};"
        else:
            return ""

    def _add_bar_labels(self, bar_labels, stacked=False, **bar_label_opts):
        if not ("ybar" in self._settings or "xbar" in self._settings):
            raise Warning("Bar labels can only be added to bar plots.")
        if not stacked:
            self._settings["nodes near coords"] = None
        st = {}
        if "color_parsed" in bar_label_opts:
            st["color"] = bar_label_opts.pop("color_parsed")
        if "opacity" in bar_label_opts:
            st["opacity"] = bar_label_opts.pop("opacity")
        if "fontsize_parsed" in bar_label_opts:
            st["font"] = bar_label_opts.pop("fontsize_parsed")
        if "rotation_parsed" in bar_label_opts:
            st["rotate"] = bar_label_opts.pop("rotation_parsed")
        if "rotation" in bar_label_opts:
            if bar_label_opts["rotation"] not in ["vertical", "horizontal"] and not isinstance(bar_label_opts["rotation"], (int, float)):
                raise Warning(f"Invalid rotation: {bar_label_opts['rotation']}. Must be one of 'vertical' or 'horizontal'.")
            if isinstance(bar_label_opts["rotation"], (int, float)):
                st["rotate"] = str(bar_label_opts["rotation"])
            elif bar_label_opts["rotation"] == "vertical":
                bar_label_opts["rotation_parsed"] = "-90"
        if "padding" in bar_label_opts and bar_label_opts["padding"] is not None:
            if stacked:
                raise Warning("Padding does not make sense for stacked bar labels.")
            st["inner sep"] = bar_label_opts.pop("padding")
        if bar_labels == []:
            st = {"opacity": 0}
        elif bar_labels is not None:
            if self._meta is not None:
                self._settings["point meta"] = "explicit symbolic"
            if not stacked:
                self._settings["nodes near coords align"] = "center"
                if "ybar" in self._settings or "ybar interval" in self._settings:
                    st["anchor"] = "south"
                elif "xbar" in self._settings or "xbar interval" in self._settings:
                    st["anchor"] = "west"
        if st:
            self._settings["nodes near coords style"] = st

    def _add_meta_column(self, values):
        if len(values) != len(self._x):
            raise Warning(f"Number of meta values ({len(values)}) does not match number of points ({len(self._x)}).")
        if not list(self._y) == list(values):
            self._meta = np.array(values)

    def _data_range(self):
        xmin, xmax = min(self._x), max(self._x)
        ymin, ymax = min(self._y), max(self._y)
        return xmin, xmax, ymin, ymax
    
    def _get_erange(self, which):
        if self._classic:
            if which == "xmin":
                if "xbar" in self._settings or "xbar interval" in self._settings:
                    data = self._y
                else:
                    data = self._x
                if self._range_with_error and self._xerr is not None:
                    if self._x_asym:
                        data = self._x - self._xerr[:,0]
                    else:
                        data = self._x - self._xerr
                if "ybar" in self._settings:
                    return min(data) - float(self._settings.get("bar width", 0)) / 2
                return min(data)
            if which == "xmax":
                if "xbar" in self._settings or "xbar interval" in self._settings:
                    data = self._y
                else:
                    data = self._x
                if self._range_with_error and self._xerr is not None:
                    if self._x_asym:
                        data = self._x + self._xerr[:,1]
                    else:
                        data = self._x + self._xerr
                if "ybar" in self._settings:
                    return max(data) + float(self._settings.get("bar width", 0)) / 2
                return max(data)
            if which == "ymin":
                if "xbar" in self._settings or "xbar interval" in self._settings:
                    data = self._x
                else:
                    data = self._y
                if self._range_with_error and self._yerr is not None:
                    if self._y_asym:
                        data = self._y - self._yerr[:,0]
                    else:
                        data = self._y - self._yerr
                if "xbar" in self._settings:
                    return min(data) - float(self._settings.get("bar width", 0)) / 2
                return min(data)
            if which == "ymax":
                if "xbar" in self._settings or "xbar interval" in self._settings:
                    data = self._x
                else:
                    data = self._y
                if self._range_with_error and self._yerr is not None:
                    if self._y_asym:
                        data = self._y + self._yerr[:,1]
                    else:
                        data = self._y + self._yerr
                if "xbar" in self._settings:
                    return max(data) + float(self._settings.get("bar width", 0)) / 2
                return max(data)
        elif "axvline" == self._settings and which in ["xmin", "xmax"]:
            return self._x
        elif "axhline" == self._settings and which in ["ymin", "ymax"]:
            return self._y
        
    def _filter(self, which, value):
        if self._classic:
            if not (which in ["ymin", "ymax"] and ("ybar" in self._settings or "ybar interval" in self._settings or "xbar" in self._settings or "xbar interval" in self._settings)):
                if isinstance(value, str):
                    value = self._axes._fig._lims[which][value]
                if which == "xmin":
                    mask = self._x >= value
                    idx_keep = np.where(self._x < value)[0]
                    if len(idx_keep) > 0:
                        idx_keep = idx_keep[-1]
                elif which == "xmax":
                    mask = self._x <= value
                    idx_keep = np.where(self._x > value)[0]
                    if len(idx_keep) > 0:
                        idx_keep = idx_keep[0]
                elif which == "ymin":
                    mask = self._y >= value
                    idx_keep = np.where(self._y < value)[0]
                    if len(idx_keep) > 0:
                        idx_keep = idx_keep[-1]
                elif which == "ymax":
                    mask = self._y <= value
                    idx_keep = np.where(self._y > value)[0]
                    if len(idx_keep) > 0:
                        idx_keep = idx_keep[0]

                else:
                    raise ValueError("Invalid filter type")

                mask[idx_keep] = True

                self._x = self._x[mask]
                self._y = self._y[mask]

                if self._xerr is not None:
                    self._xerr = self._xerr[mask]

                if self._yerr is not None:
                    self._yerr = self._yerr[mask]

                if self._meta is not None:
                    self._meta = self._meta[mask]

                if "scatter" in self._settings:
                    if self._colors is not None:
                        self._colors = self._colors[mask]
                    if self._sizes is not None:
                        self._sizes = self._sizes[mask]
                elif "quiver" in self._settings:
                    self._u = self._u[mask]
                    self._v = self._v[mask]
                    if self._c is not None:
                        self._c = self._c[mask]
                if len(self._x) == 0:
                    self._axes._remove_graph(self)
    def _check_equal(self, x,y):
        if self._classic:
            return np.array_equal(np.asarray(x),self._x) and np.array_equal(np.asarray(y),self._y)
        return False
    def _get_points(self):
        if self._classic:
            return self._x, self._y
        return None, None
    
    def _reduce_points(self, limit):
        if self._classic and not("xbar" in self._settings or "xbar interval" in self._settings or "ybar" in self._settings or "ybar interval" in self._settings):
            xm, xmode, xbase = self._axes._get_limit("xmin")
            xM, _, _ = self._axes._get_limit("xmax")
            ym, ymode, ybase = self._axes._get_limit("ymin")
            yM, _, _ = self._axes._get_limit("ymax")
            if xm == None: xm = self._get_erange("xmin")
            if xM == None: xM = self._get_erange("xmax")
            if ym == None: ym = self._get_erange("ymin")
            if yM == None: yM = self._get_erange("ymax")
            assert xm != None and xM != None and ym != None and yM != None
            l = len(self._x)
            if l > limit:
                if TikzConfig.REDUCE_METHOD == 0 or "stackplot" in self._settings:
                    if "stackplot" in self._settings and TikzConfig.REDUCE_METHOD != 0:
                        print("Warning: advanced point reduction methods are not yet supported for stackplot, simple reduction (mode 0) will be used instead.")
                    idx_keep = np.linspace(0, l-1, limit, dtype=int)
                    self._x = self._x[idx_keep]
                    self._y = self._y[idx_keep]
                    if self._xerr is not None:
                        self._xerr = self._xerr[idx_keep]
                    if self._yerr is not None:
                        self._yerr = self._yerr[idx_keep]
                elif TikzConfig.REDUCE_METHOD in [1,2]:
                    if xmode == "log":
                        fac = xM / xm
                        if fac > 0: fac = np.log(fac) / np.log(xbase)
                        else: fac = 1
                        vis_x = np.log(self._x) / fac
                    else:
                        fac = xM - xm
                        if fac == 0: fac = 1
                        vis_x = self._x / fac
                    if ymode == "log":
                        fac = yM / ym
                        if fac > 0: fac = np.log(fac) / np.log(ybase)
                        else: fac = 1
                        vis_y = np.log(self._y) / fac
                    else:
                        fac = yM - ym
                        if fac == 0: fac = 1
                        vis_y = self._y / fac
                    while len(self._x) > limit:
                        if TikzConfig.REDUCE_METHOD == 1:
                            dx1 = vis_x[1:-1] - vis_x[:-2]
                            dy1 = vis_y[1:-1] - vis_y[:-2]
                            dx2 = vis_x[2:] - vis_x[1:-1]
                            dy2 = vis_y[2:] - vis_y[1:-1]
                            crit = np.hypot(dx1, dy1) + np.hypot(dx2, dy2)
                        else: #TikzConfig.REDUCE_METHOD == 2:
                            x0, x1, x2 = vis_x[:-2], vis_x[1:-1], vis_x[2:]
                            y0, y1, y2 = vis_y[:-2], vis_y[1:-1], vis_y[2:]
                            crit = np.abs((x1 - x0)*(y2 - y0) - (y1 - y0)*(x2 - x0))
                        idx_remove = np.argmin(crit)+1
                        if idx_remove == len(crit): idx_remove -= 1
                        mask = np.ones(len(self._x), dtype=bool)
                        mask[idx_remove] = False
                        self._x = self._x[mask]
                        self._y = self._y[mask]
                        vis_x = vis_x[mask]
                        vis_y = vis_y[mask]
                        if self._xerr is not None:
                            self._xerr = self._xerr[mask]
                        if self._yerr is not None:
                            self._yerr = self._yerr[mask]
                        if "scatter" in self._settings:
                            if self._colors is not None:
                                self._colors = self._colors[mask]
                            if self._sizes is not None:
                                self._sizes = self._sizes[mask]
                        if "quiver" in self._settings:
                            self._u = self._u[mask]
                            self._v = self._v[mask]
                            if self._c is not None:
                                self._c = self._c[mask]

class Graph3(BaseGraph):
    def __init__(self, axes, coordinates, settings={}, xerr=None, yerr=None, zerr=None, path_name=None, **style):
        super().__init__()
        self._axes = axes
        self._classic = False
        if isinstance(coordinates, tuple):
            self._classic = True
            x,y,z=coordinates
            self._x = np.asarray(x)
            self._y = np.asarray(y)
            self._z = np.asarray(z)
            mask = np.isfinite(self._x) & np.isfinite(self._y) & np.isfinite(self._z)
            self._x = self._x[mask]
            self._y = self._y[mask]
            self._z = self._z[mask]
            n = len(self._x)
            self._xerr, self._x_asym = self._normalize_error(xerr, n)
            self._yerr, self._y_asym = self._normalize_error(yerr, n)
            self._zerr, self._z_asym = self._normalize_error(zerr, n)
            if self._xerr is not None:
                self._xerr = np.asarray(self._xerr)[mask]
            if self._yerr is not None:
                self._yerr = np.asarray(self._yerr)[mask]
            if self._zerr is not None:
                self._zerr = np.asarray(self._zerr)[mask]
        else:
            self._special = coordinates
        self._style = style
        if settings != {} and settings is not None:
            self._settings = settings
        if "scatter" in self._settings:
            self._st_dict = {}
            self._p_dict = {}
            self._colors = None
        if isinstance(coordinates, tuple):
            self._classic = True
            x,y,z=coordinates
            if not isinstance(x, Iterable):
                x = [x]
            if not isinstance(y, Iterable):
                y = [y]
            if not isinstance(z, Iterable):
                z = [z]
            self._x = np.asarray(x)
            self._y = np.asarray(y)
            self._z = np.asarray(z)
            self._meta = None
            mask = np.isfinite(self._x) & np.isfinite(self._y) & np.isfinite(self._z)
            self._x = self._x[mask]
            self._y = self._y[mask]
            self._z = self._z[mask]
            n = len(self._x)
            self._xerr, self._x_asym = self._normalize_error(xerr, n)
            self._yerr, self._y_asym = self._normalize_error(yerr, n)
            self._zerr, self._z_asym = self._normalize_error(zerr, n)
            if self._xerr is not None:
                self._xerr = np.asarray(self._xerr)[mask]
            if self._yerr is not None:
                self._yerr = np.asarray(self._yerr)[mask]
            if self._zerr is not None:
                self._zerr = np.asarray(self._zerr)[mask]
            if "scatter" in self._settings:
                c = self._style.get("c", self._style.get("color", None))
                if c is not None:
                    try:
                        if len(c) == n:
                            self._colors = np.asarray(c)[mask]
                    except: pass
                s = self._style.get("ms", self._style.get("markersize", None))
                if s is not None:
                    try:
                        if len(s) == n:
                            self._sizes = np.asarray(s)[mask]
                    except: pass
                if self._colors is None and self._sizes is None:
                    self._settings.pop("scatter")
        else:
            self._special = coordinates
        self._label = None
        if self._settings == None: self._settings = {}

        self._opacity = 1
        self._path_name = path_name
        if self._settings.get("fill") or "bar3d" in self._settings:
            self._has_color = True
        else:
            self._has_color = False
        self._style_str = None

    def _header(self):
        cols = ["x", "y", "z"]
        if self._xerr is not None:
            if self._x_asym:
                cols += ["xerrminus", "xerrplus"]
            else:
                cols.append("xerror")
        if self._yerr is not None:
            if self._y_asym:
                cols += ["yerrminus", "yerrplus"]
            else:
                cols.append("yerror")
        if self._zerr is not None:
            if self._z_asym:
                cols += ["zerrminus", "zerrplus"]
            else:
                cols.append("zerror")
        if "bar3d" in self._settings:
            cols += ["dx", "dy", "dz"]
        elif "scatter" in self._settings:
            if "cmap" in self._style:
                cols.append("color")
            else:
                if self._p_dict:
                    cols.append("label")                
            if self._sizes is not None:
                    cols.append("size")
        elif self._meta is not None:
            cols.append("meta")
        return " ".join(cols)

    def _rows(self):    
        rows = []
        bars3d = False
        dx = dy = dz = []
        if "bar3d" in self._settings:
            dx, dy, dz = self._settings.pop("dx"), self._settings.pop("dy"), self._settings.pop("dz")
            assert dx is not None and dy is not None and dz is not None
            assert len(dx) == len(dy) == len(dz) == len(self._x)
            bars3d = True
        for i in range(len(self._x)):
            line = [self._x[i], self._y[i], self._z[i]]
            if self._xerr is not None:
                if self._x_asym:
                    line += list(self._xerr[i])
                else:
                    line.append(self._xerr[i])
            if self._yerr is not None:
                if self._y_asym:
                    line += list(self._yerr[i])
                else:
                    line.append(self._yerr[i])
            if self._zerr is not None:
                if self._z_asym:
                    line += list(self._zerr[i])
                else:
                    line.append(self._zerr[i])
            if bars3d:
                line += [dx[i], dy[i], dz[i]]
            if "scatter" in self._settings:
                if "cmap" in self._style and self._colors is not None:
                    line.append(self._colors[i])
                else:
                    if self._p_dict:
                        line.append(self._p_dict[i])
                if self._sizes is not None:
                    line.append(f"{self._sizes[i]:.9f} pt")
            if self._meta is not None:
                line.append(self._meta[i])
            rows.append(" ".join(str(v) for v in line))
        return "\n".join(rows)
    
    def _to_tex(self, filename, label_opts=None):
        if "bar3d" in self._settings:
            visible_faces = self._axes._visible_faces
            cols = self._settings.pop("facecolors", [self._settings.pop("facecolor", "black")] * len(visible_faces))
            ec = self._axes._match_color(self._settings.pop("edgecolor", "black"))
            c = []
            for col in cols:
                if isinstance(col, str):
                    c.append(col)
                else:
                    rgb, _ = col
                    rgb = [v / 255 for v in rgb]
                    self._axes._add_col(*rgb)
                    c.append(f"c{rgb[0]:.3f}{rgb[1]:.3f}{rgb[2]:.3f}".replace(".", ""))
            self._settings["bar3d"] = f"{{c1={ec}, {', '.join(f'c{i+2}={c[i]}' for i in range(len(visible_faces)))}}}"
        style = self._style_string()
        if self._classic:
            header = self._header()
            rows = self._rows()
            table_opts = "x=x,y=y,z=z"
            if self._xerr is not None:
                table_opts += ",x error=xerror"
            if self._yerr is not None:
                table_opts += ",y error=yerror"
            if self._zerr is not None:
                table_opts += ",z error=zerror"
            if "scatter" in self._settings:
                if "cmap" in self._style:
                    table_opts += ",meta=color"
                elif self._p_dict:
                    table_opts += ",meta=label"
            elif self._meta is not None:
                table_opts += ",meta=meta"
            datapoints = f"{header}\n{rows}\n"
            if TikzConfig.SAVE_DATAPOINTS:
                datapoints = self._save_data(datapoints, filename).replace(r"\\", r"/")
            if not TikzConfig.SAVE_DATAPOINTS or (TikzConfig.SAVE_DATAPOINTS and not TikzConfig.UPDATE_DATA_ONLY):
                if self._label and (self._axes._legend_on or self._axes._overlay_legend):
                    if label_opts:
                        l = f"\\addlegendentry[{label_opts}]{{{tex_text(self._label)}}}"
                    else:
                        l = f"\\addlegendentry{{{tex_text(self._label)}}}"
                    if self._axes._legend_on:
                        return f"\\addplot3 [{style}] table [{table_opts}] {{{datapoints}}};{l}"
                return f"\\addplot3 [forget plot,\n{style}] table [{table_opts}] {{{datapoints}}};"
            return ""
        elif TikzConfig.SAVE_DATAPOINTS or not (TikzConfig.SAVE_DATAPOINTS and not TikzConfig.UPDATE_STYLE_ONLY):
            if self._label and self._axes._legend_on:
                if label_opts:
                    return f"\\addplot3 [{style}] {self._special};\\addlegendentry[{label_opts}]{{{tex_text(self._label)}}}"
                return f"\\addplot3 [{style}] {self._special};\\addlegendentry{{{tex_text(self._label)}}}"
            return f"""\\addplot3 [forget plot,\n{style}] {self._special};"""
        else:
            return ""

    def _add_meta_column(self, values):
        if len(values) != len(self._x):
            raise Warning(f"Number of meta values ({len(values)}) does not match number of points ({len(self._x)}).")
        if not list(self._z) == list(values):
            self._meta = np.array(values)
    
    def _data_range(self):
        xmin = min(self._x)
        if "bar3d" in self._settings:
            xmax = max(self._x + self._settings["dx"])
        else:
            xmax = max(self._x)
        ymin = min(self._y)
        if "bar3d" in self._settings:
            ymax = max(self._y + self._settings["dy"])
        else:
            ymax = max(self._y)
        zmin = min(self._z)
        if "bar3d" in self._settings:
            zmax = max(self._z + self._settings["dz"])
        else:
            zmax = max(self._z)
        return xmin, xmax, ymin, ymax, zmin, zmax
    
    def _get_erange(self, which):
        if which == "xmin":
            return min(self._x)
        if which == "xmax":
            if "bar3d" in self._settings:
                return max(self._x + self._settings["dx"])
            return max(self._x)
        if which == "ymin":
            return min(self._y)
        if which == "ymax":
            if "bar3d" in self._settings:
                return max(self._y + self._settings["dy"])
            return max(self._y)
        if which == "zmin":
            return min(self._z)
        if which == "zmax":
            if "bar3d" in self._settings:
                return max(self._z + self._settings["dz"])
            return max(self._z)    
        
    def _filter(self, which, value):
        if self._classic and "mesh" not in self._settings and "surf" not in self._settings and "bar3d" not in self._settings:
            if which == "xmin":
                mask = self._x >= value
                idx_keep = np.where(self._x < value)[0]
                if len(idx_keep) > 0:
                    idx_keep = idx_keep[-1]
            elif which == "xmax":
                mask = self._x <= value
                idx_keep = np.where(self._x > value)[0]
                if len(idx_keep) > 0:
                    idx_keep = idx_keep[0]
            elif which == "ymin":
                mask = self._y >= value
                idx_keep = np.where(self._y < value)[0]
                if len(idx_keep) > 0:
                    idx_keep = idx_keep[-1]
            elif which == "ymax":
                mask = self._y <= value
                idx_keep = np.where(self._y > value)[0]
                if len(idx_keep) > 0:
                    idx_keep = idx_keep[0]
            elif which == "zmin":
                mask = self._z >= value
                idx_keep = np.where(self._z < value)[0]
                if len(idx_keep) > 0:
                    idx_keep = idx_keep[-1]
            elif which == "zmax":
                mask = self._z <= value
                idx_keep = np.where(self._z > value)[0]
                if len(idx_keep) > 0:
                    idx_keep = idx_keep[0]

            else:
                raise ValueError("Invalid filter type")

            mask[idx_keep] = True

            self._x = self._x[mask]
            self._y = self._y[mask]
            self._z = self._z[mask]

            if self._xerr is not None:
                self._xerr = self._xerr[mask]

            if self._yerr is not None:
                self._yerr = self._yerr[mask]

            if self._zerr is not None:
                self._zerr = self._zerr[mask]

    def _check_equal(self, x,y,z):
        if self._classic:
            return np.array_equal(np.asarray(x),self._x) and np.array_equal(np.asarray(y),self._y) and np.array_equal(np.asarray(z),self._z)
        return False
    
    def _reduce_points(self, limit, logx=False, logy=False, logz=False):
        if self._classic:
            l = len(self._x)
            if l > limit:
                if TikzConfig.REDUCE_METHOD == 0:
                    idx_keep = np.linspace(0, l-1, limit, dtype=int)
                    self._x = self._x[idx_keep]
                    self._y = self._y[idx_keep]
                    self._z = self._z[idx_keep]
                    if self._xerr is not None:
                        self._xerr = self._xerr[idx_keep]
                    if self._yerr is not None:
                        self._yerr = self._yerr[idx_keep]
                    if self._zerr is not None:
                        self._zerr = self._zerr[idx_keep]
                elif TikzConfig.REDUCE_METHOD in [1,2]:
                    if logx:
                        vis_x = np.log(self._x)
                    else:
                        vis_x = self._x
                    if logy:
                        vis_y = np.log(self._y)
                    else:
                        vis_y = self._y
                    if logz:
                        vis_z = np.log(self._z)
                    else:
                        vis_z = self._z
                    while len(self._x) > limit:
                        if TikzConfig.REDUCE_METHOD == 1:
                            dx1 = vis_x[1:-1] - vis_x[:-2]
                            dy1 = vis_y[1:-1] - vis_y[:-2]
                            dz1 = vis_z[1:-1] - vis_z[:-2]
                            dx2 = vis_x[2:] - vis_x[1:-1]
                            dy2 = vis_y[2:] - vis_y[1:-1]
                            dz2 = vis_z[2:] - vis_z[1:-1]
                            crit = np.hypot(np.hypot(dx1, dy1), dz1) + np.hypot(np.hypot(dx2, dy2), dz2)
                        else: #TikzConfig.REDUCE_METHOD == 2:
                            x0, x1, x2 = vis_x[:-2], vis_x[1:-1], vis_x[2:]
                            y0, y1, y2 = vis_y[:-2], vis_y[1:-1], vis_y[2:]
                            z0, z1, z2 = vis_z[:-2], vis_z[1:-1], vis_z[2:]
                            v1 = np.stack([x1 - x0, y1 - y0, z1 - z0], axis=-1)
                            v2 = np.stack([x2 - x1, y2 - y1, z2 - z1], axis=-1)
                            cross = np.cross(v1, v2)
                            crit = np.linalg.norm(cross, axis=-1)
                        idx_remove = np.argmin(crit)+1
                        if idx_remove == len(crit): idx_remove -= 1
                        mask = np.ones(len(self._x), dtype=bool)
                        mask[idx_remove] = False
                        self._x = self._x[mask]
                        self._y = self._y[mask]
                        self._z = self._z[mask]
                        vis_x = vis_x[mask]
                        vis_y = vis_y[mask]
                        vis_z = vis_z[mask]
                        if self._xerr is not None:
                            self._xerr = self._xerr[mask]
                        if self._yerr is not None:
                            self._yerr = self._yerr[mask]
                        if self._zerr is not None:
                            self._zerr = self._zerr[mask]
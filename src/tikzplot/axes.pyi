from re import L
from typing import Any, Optional, Sequence, Tuple, Union, Literal, Callable
import numpy as np
from .colorbar import Colorbar
from .elements import Graph
from .pie import Pie

ArrayLike = Union[Sequence[float|int], np.ndarray]
ColorLike = Union[str, Sequence[float], Sequence[Sequence[float] | ArrayLike], np.ndarray, None]
LineStyle = Literal["-", "--", "-.", ":", "solid", "dashed", "dashdot", "none", ""]
MarkerStyle = Literal["o", "s", "^", "v", "x", "+", ".", "*", "None", ""]
FontSize = Literal["xx-small", "x-small", "small", "medium", "large", "x-large", "xx-large"] | int
HatchStyle = Literal["/", "\\", "|", "-", "+", "x", ".", "*"]


class BaseAxes:   
    def plot(self, x: ArrayLike = ..., y: ArrayLike = ..., fmt: Optional[str] = ...,*, alpha: float = 1.0, color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ...,
             linestyle: Optional[LineStyle] = ..., ls: Optional[LineStyle] = ..., linewidth: Optional[float]= ..., lw: Optional[float] = ...,
             marker: Optional[MarkerStyle] = ..., markersize: Optional[float] = ..., ms: Optional[float] = ...,  label:Optional[str]=...) -> Graph:
        """
        Draw a general plot to the selected axis.

        Parameters
        ----------
        x,y : ArrayLike or float
            Datapoints

        fmt: str, optional
            Style

        alpha: float, optional
            Opacity

        color or c: all matplotlib color formats (without X11/xkcd), optional
            color of line and markers: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible

        label: str, optional
            Legned entry

        linestyle or ls: str, optional
            Line style

        linewidth or lw: float, optional
            Line width in pt
        
        marker: str, optional
            Marker type

        markersize or ms: float, optional
            Mark size in pt
        """
        ...

    def scatter(self, x: ArrayLike = ..., y: ArrayLike = ..., fmt: Optional[str] = ..., *,alpha: float = 1.0, color: Optional[Union[Sequence[ColorLike], ColorLike]] = ..., c: Optional[ColorLike] = ...,
             marker: Optional[MarkerStyle] = ..., markersize: Optional[Union[ArrayLike, float]] = ..., s: Optional[Union[ArrayLike, float]] = ...,  label:Optional[str]=..., cmap: Optional[Union[str, Colorbar]] = ..., vmin: Optional[float] = ..., vmax: Optional[float] = ...) -> Graph:
        """
        Draw a scatter plot to the selected axis.
        
        Parameters
        ----------
        x,y : ArrayLike or float
            Datapoints

        fmt: str, optional
            Style

        alpha: float, optional
            Opacity

        color or c: array like or single: all matplotlib color formats (without X11/xkcd) or float for colormap, optional
            color of line and markers: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible. Note that if the sequence if of the same length as x, it will be interpreted as color sequence for each point, otherwise it will be interpreted as a single color for all points.

        label: str, optional
            Legned entry
        
        marker: str, optional
            Marker type

        markersize or s: ArrayLike or float, optional
            Mark size in pt (or in 1/50 pt for s), if a sequence of same length as x, it will be interpreted as size for each point, otherwise it will be interpreted as a single size for all points.

        cmap: str or Colorbar, optional
            Colormap for scatter points, if color is given as float or sequence of floats. Can be a colormap name or a Colorbar object.

        vmin, vmax: float, optional
            Colorbar limits for scatter points, if color is given sequence of floats and cmap is given as string, otherwise ignored. If cmap is given as str and no vmin or vmax is provided, they will be set to the min and max of color sequence.
        """
        ...

    def quiver(self, *args, pivot: Literal["tail", "middle", "tip"]="tail", scale:float=1.0, alpha: float = 1.0, color: Optional[Union[Sequence[ColorLike], ColorLike]] = ..., c: Optional[ColorLike] = ...,
             linewidth: Optional[float]= ..., lw: Optional[float] = ..., cmap: Optional[Union[str, Colorbar]] = ..., width: Optional[float] = ...) -> Graph:
        """
        Draw a quiver plot to the selected axis.

        Parameters
        ----------
        args : ArrayLike
            Datapoints for quiver plot, (X, Y, U, V, C) or (U, V) for grid (thus 2, 4 or 5 args).

        pivot: {"tail", "middle", "tip"}, optional
            The part of the arrow that is at the grid point. Default is "tail".

        scale: float, optional
            Scale factor for arrows. Default is 1.0.

        alpha: float, optional
            Opacity

        color or c: ColorLike, optional:
            all matplotlib color formats (without X11/xkcd)

        width or linewidth or lw: float, optional
            Line width in pt

        cmap: str or list (R, G, B), optional
            Colormap for quiver arrows, if color is given as float or sequence of floats. Can be a colormap name or a Colorbar object.
        """
        ...

    def streamplot(self, x, y, u, v, density: float = 1.0, linewidth: float|None = ..., color: Optional[ColorLike] = ..., cmap: Optional[str] = ..., arrowsize: float = 1.0, minlength: float = 0.1, maxlength: float = 4.0, integration_direction: Literal["forward", "backward", "both"] = "both", broken_streamlines: bool = True, integration_max_step_scale: float = 1.0, integration_max_error_scale: float = 1.0, num_arrows: int = 1) -> Graph:
        """
        Draw a stream plot to the selected axis.

        Parameters
        ----------
        x,y : ArrayLike
            Grid points for vector field

        u,v : ArrayLike
            Vector components at each grid point

        density: float, optional
            Controls the closeness of streamlines. Higher values result in more streamlines. Default is 1.0.

        linewidth: float, optional
            Line width in pt

        color: ColorLike, optional
            Color of streamlines. cmap has priority.

        cmap: str, optional
            Colormap name for streamlines, if color is not provided.

        arrowsize: float, optional
            Size of arrows along streamlines. Default is 1.0.

        minlength: float, optional
            Minimum length of streamlines (relative, where 1 is the dimension of the domain). Streamlines shorter than this will be discarded. Default is 0.1.

        maxlength: float, optional
            Maximum length of streamlines (relative, where 1 is the dimension of the domain). Streamlines longer than this will be truncated. Default is 4.0.

        integration_direction: {"forward", "backward", "both"}, optional
            Direction of integration for streamlines. Default is "both".

        broken_streamlines: bool, optional
            If True, streamlines will be broken when they come too close to each other. Default is True.

        integration_max_step_scale: float, optional
            Scale factor for the maximum step size during integration. Default is 1.0.

        integration_max_error_scale: float, optional
            Scale factor for the maximum error tolerance during integration. Default is 1.0.

        num_arrows: int, optional
            Number of arrows to draw along each streamline. Default is 1.
        """
        ...
    def contour(self, *args: Any, levels: Optional[Sequence[float]] = None, cmap: Optional[str] = None, colors: Optional[Sequence[ColorLike]] = None, vmin: Optional[float] = None, vmax: Optional[float] = None, alpha: float = 1.0, linewidth: Optional[float] = None, lw: Optional[float] = None, linestyle: Optional[LineStyle] = None, ls: Optional[LineStyle] = None, labels: bool = False) -> Graph:
        """
        Draw a contour plot to the selected axis.
        
        Parameters
        ----------
        args : ArrayLike
            Datapoints for contour plot, (X, Y, Z) or (Z) for grid (thus 1 or 3 args).

        levels: int or sequence of float, optional
            Number of contour levels to draw or list of level values. If not provided, but colors is set, it will match the length, otherwise it will be set to a value of 7 or less.

        cmap: str, optional
            Colormap name for lines, if colors is not provided.

        colors: sequence of ColorLike, optional
            List of colors for lines. If provided, it will override cmap. It will pair with levels if provided.

        vmin, vmax: float, optional
            Normalization values, if not set, they will be set to the min and max of Z.

        alpha: float, optional
            Opacity

        linewidth or lw: float, optional
            Line width in pt

        linestyle or ls: str, optional
            Line style

        labels: bool, optional
            Whether to draw labels on the contour lines. Default is False.
        """
        ...

    def semilogy(self, x: ArrayLike = ..., y: ArrayLike = ..., base: Optional[float] = 10,  fmt: Optional[str] = ...,*, alpha: float = 1.0, color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ...,
             linestyle: Optional[LineStyle] = ..., ls: Optional[LineStyle] = ..., linewidth: Optional[float]= ..., lw: Optional[float] = ...,
             marker: Optional[MarkerStyle] = ..., markersize: Optional[float] = ..., ms: Optional[float] = ...,  label:Optional[str]=...) -> Graph:
        """
        Draw a general plot to the selected axis and change the current y-axis into log mode.

        Parameters
        ----------
        x,y : ArrayLike or float
            Datapoints

        base: float, optional
            Log basis, default 10

        fmt: str, optional
            Style

        alpha: float, optional
            Opacity

        color or c: all matplotlib color formats (without X11/xkcd), optional
            color of line and markers: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible

        label: str, optional
            Legned entry

        linestyle or ls: str, optional
            Line style

        linewidth or lw: float, optional
            Line width in pt
        
        marker: str, optional
            Marker type

        markersize or ms: float, optional
            Mark size in pt
        """
        ...
    def errorbar(self, x: ArrayLike = ..., y: ArrayLike = ..., yerr: Optional[ArrayLike | float] = ..., xerr: Optional[ArrayLike | float] = ..., fmt: Optional[str] = ..., *, alpha: float = 1.0, color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ...,
             linestyle: Optional[LineStyle] = ..., ls: Optional[LineStyle] = ..., linewidth: Optional[float]= ..., lw: Optional[float] = ...,
             marker: Optional[MarkerStyle] = ..., markersize: Optional[float] = ..., ms: Optional[float] = ...,  label: Optional[str]= ..., ecolor: Optional[ColorLike] = ..., elinewidth: Optional[float] = ..., capsize: Optional[float] = ..., elinestyle: Optional[LineStyle] = ...) -> Graph:
        """
        Draw a plot with errrorbars to the selected axis.

        Parameters
        ----------
        x,y : ArrayLike or float
            Datapoints

        yerr, xerr: ArrayLike or float
            Datapoint error (constant, symmetric, asymmetric)

        fmt: str, optional
            Style

        alpha: float, optional
            Opacity

        color or c: all matplotlib color formats (without X11/xkcd), optional
            color of line and markers: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible

        label: str, optional
            Legned entry

        linestyle or ls: str, optional
            Line style

        linewidth or lw: float, optional
            Line width in pt
        
        marker: str, optional
            Marker type

        markersize or ms: float, optional
            Mark size in pt

        ecolor: float, optional
            Color of errorbar

        elinewidth: float, optional
            Errorbar line width in pt

        capsize: float, optional
            Errorbar cap length in pt

        elinestyle: str, optional
            Errorbar line style
        """
        ...
    def stem(self, *args: Any, orientation: Literal["horizontal","vertical"] = "vertical", linefmt:Optional[str] = ..., markerfmt:Optional[str]=...,
             label:Optional[str]=...) -> Graph: 
        """
        Draw a stem plot to the selected axis.
        Parameters
        ----------
        locs, heads: ArrayLike
            Datapoints for plot, (x,y) for vertical, (y,x) for horizontal

        orientation: {"vertical", "horizontal"}, default "vertical
            Orientation of stems

        alpha: float, optional
            Opacity

        linefmt, markerfmt: str, optional
            Short style of line and marker

        label: str, optional
            Legend entry
        """
        ...
    def fill_between(
        self,
        x: ArrayLike,
        y1: ArrayLike,
        y2: Optional[ArrayLike] = ...,
        alpha: float = 1.0,
        color: Optional[ColorLike] = ...,
        c: Optional[ColorLike] = ...,
        label: Optional[str] = ...,
        hatch: Optional[str] = ...,
        hatch_color: Optional[ColorLike] = ...,
        hatch_linewidth: Optional[float] = ...,
        hatch_distance: Optional[float] = ...,
    ) -> Graph: 
        """
        Fill space between two plots (or a single plot and x-axis).

        Parameters
        ----------
        x,y1, y2 : ArrayLike or float (y2 optional)
            Datapoints, if matched with existing plot, that line will be recycled to save tikz memory.

        alpha: float, optional
            Opacity

        color or c: all matplotlib color formats (without X11/xkcd), optional
            Fill color: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible

        label: str, optional
            Legend entry

        hatch: str, optional
            The hatch pattern to use for filling the bars. Can be a string of characters that define the hatch pattern (e.g., '/', '\\', '|', '-', '+', 'x', '.', '*'). If not provided, no hatching is applied.

        hatch_color: ColorLike, optional
            The color of the hatch pattern. If not provided, the default color cycle is used.

        hatch_linewidth: float, optional
            The line width of the hatch pattern in points. If not provided, the default line width is used.

        hatch_distance: float, optional
            The distance between hatch lines in points. If not provided, the default distance is used.
        """
        ...

    def text(self, x: float, y: float, s: str, alpha: float = 1, color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ..., fontsize: Optional[FontSize] = ..., on_top: bool = True, size: Optional[FontSize] = ..., backgroundcolor: Optional[ColorLike] = ..., horizontalalignment: Literal["left", "center", "right"] = "center", ha: Literal["left", "center", "right"] = "center", verticalalignment: Literal["bottom", "center", "top"] = "center", va: Literal["bottom", "center", "top"] = "center", rotation: float = 0, label: Optional[str] = ...) -> None:
        """
        Add text to the selected axis.

        Parameters
        ----------
        x,y: float
            Text position in axis coordinates

        s: str
            Text content

        color or c: all matplotlib color formats (without X11/xkcd), optional
            Text color: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible

        fontsize or size: FontSize, optional
            Font size

        on_top: bool, optional
            Draw text on top of other elements (True by default)

        backgroundcolor: all matplotlib color formats (without X11/xkcd), optional
            Background color of text box: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible

        horizontalalignment or ha: {"center", "left", "right"}, optional
            Horizontal alignment of text

        verticalalignment or va: {"center", "top", "bottom"}, optional
            Vertical alignment of text

        rotation: float or {"vertical", "horizontal"}, optional
            Rotation angle in degrees or preset rotation

        label: str, optional
            Legend entry
        """
        ...

    def annotate(self, text: str, xy: Tuple[float|int, float|int], xytext: Optional[Tuple[float|int, float|int]] = None, arrowprops: Optional[dict] = None, alpha: float = 1, color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ..., fontsize: Optional[FontSize] = ..., size: Optional[FontSize] = ..., backgroundcolor: Optional[ColorLike] = ..., horizontalalignment: Literal["left", "center", "right"] = "center", ha: Literal["left", "center", "right"] = "center", verticalalignment: Literal["bottom", "center", "top"] = "center", va: Literal["bottom", "center", "top"] = "center", rotation: float = 0, label: Optional[str] = ...) -> None:
        """
        Add an annotation with optional arrow to the selected axis.

        Parameters
        ----------
        text: str
            Annotation text

        xy: tuple of float
            Point (x,y) to annotate in axis coordinates

        xytext: tuple of float, optional
            Position (x,y) of the text in axis coordinates. If not provided, only text will be displayed at specified location (same as using text() method).

        arrowprops: dict, optional
            Dictionary of properties for the arrow. If not provided, no arrow will be drawn. Possible keys include 'arrowstyle', 'color', 'c', 'linewidth', 'lw', 'linestyle', 'ls', 'alpha'. For 'arrowstyle', basic LaTeX arrow styles are allowed ('>', '<', '|', 'stealth', 'latex', etc., separated by '-' to indicate side). 

        alpha: float, optional
            Opacity

        color or c: all matplotlib color formats (without X11/xkcd), optional
            Text color: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible

        fontsize or size: FontSize, optional
            Font size

        backgroundcolor: all matplotlib color formats (without X11/xkcd), optional
            Background color of text box: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible

        horizontalalignment or ha: {"center", "left", "right"}, optional
            Horizontal alignment of text

        verticalalignment or va: {"center", "top", "bottom"}, optional
            Vertical alignment of text

        rotation: float or {"vertical", "horizontal"}, optional
            Rotation angle in degrees or preset rotation

        label: str, optional
            Legend entry
        """
        ...

    def hlines(
        self,
        y: Union[float, ArrayLike],
        xmin: Union[float, ArrayLike],
        xmax: Union[float, ArrayLike],
        colors: Union[str, Sequence[str]] = "k",
        linestyles: Union[str, Sequence[str]] = "solid",
        label: Optional[str] = None, color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ..., linewidth: Optional[float] = ..., lw: Optional[float] = ..., linestyle: Optional[LineStyle] = ..., ls: Optional[LineStyle] = ..., alpha: float = 1.0
    ) -> list[Graph]: 
        """
        Draw horizontal lines to the selected axis.
        """
        ...
    def vlines(
        self,
        x: Union[float, ArrayLike],
        ymin: Union[float, ArrayLike],
        ymax: Union[float, ArrayLike],
        colors: Union[str, Sequence[str]] = "k",
        linestyles: Union[str, Sequence[str]] = "solid",
        label: Optional[str] = None, color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ..., linewidth: Optional[float] = ..., lw: Optional[float] = ..., linestyle: Optional[LineStyle] = ..., ls: Optional[LineStyle] = ..., alpha: float = 1.0
    ) -> list[Graph]: 
        """
        Draw vertical lines to the selected axis.
        """
        ...
    def hist(
        self,
        x: Union[ArrayLike, Sequence[ArrayLike]],
        bins: int | ArrayLike = 10,
        *,
        weight: ArrayLike | None = None,
        density: bool = False,
        cumulative: bool = False,
        histtype: Literal["bar", "barstacked", "step", "stepfilled"] = "bar",
        orientation: Literal["horizontal","vertical"] = "vertical",
        rwidth: float | None = None,
        range: Tuple[float,float] | None = None,
        alpha: float = 1.0,
        color: ColorLike | Sequence[ColorLike]|None = ...,
        facecolor: ColorLike | Sequence[ColorLike]|None = ...,
        fc: ColorLike | Sequence[ColorLike]|None = ...,
        edgecolor: ColorLike | Sequence[ColorLike]|None = ...,
        ec: ColorLike | Sequence[ColorLike]|None = ...,
        align: Literal["left", "mid", "right"]|None = ...,
        stacked: bool = False,
        fill: bool = True,
        hatch: str|Sequence[str]|None = ...,
        hatch_color: ColorLike|Sequence[ColorLike]|None = ...,
        hatch_linewidth: float|Sequence[float]|None = ...,
        hatch_distance: float|Sequence[float]|None = ...,
        label: Optional[str|Sequence[str]]|None = ...,
        #**kwargs: Any
    ) -> Sequence[Graph]: 
        """
        Draw histogram to the selected axis.

        Parameters
        ----------
        x: ArrayLike or sequence of ArrayLike
            Data to be histogrammed. If a sequence of arrays is given, each array is histogrammed separately and the result is stacked (if stacked=True) or overlaid.
        
        bins: int or sequence of float, optional
            Number of bins or bin edges. If an integer is given, it defines the number of equal-width bins in the given range (10 by default). If a sequence is given, it defines the bin edges, including the rightmost edge.
        
        density: bool, optional
            If True, the histogram is normalized to form a probability density, i.e., the area under the histogram will sum to 1. Default is False.
        
        cumulative: bool, optional
            If True, the histogram is cumulative, i.e., each bin will contain the sum of all previous bins. Default is False.

        histtype: {"bar", "barstacked", "step", "stepfilled"}, optional
            The type of histogram to draw. "bar" (default) draws a traditional bar histogram, "barstacked" draws a stacked bar histogram, "step" draws a line plot that represents the histogram, and "stepfilled" draws a filled step plot.

        orientation: {"horizontal", "vertical"}, optional
            The orientation of the histogram. "vertical" (default) draws vertical bars, while "horizontal" draws horizontal bars.

        rwidth: float, optional
            The relative width of the bars as a fraction of the bin width. If None (default), the bars will be drawn with full width.

        range: tuple of float, optional
            The lower and upper range of the bins. If not provided, the range is automatically determined from the data.

        alpha: float, optional
            Opacity between 0 and 1.

        color, facecolor, fc, edgecolor, ec: ColorLike, optional
            The color of the bars. Can be a single color or a sequence of colors for multiple datasets. If not provided, the default color cycle is used.

        align: {"left", "mid", "right"}, optional
            The alignment of the bars. "mid" (default) centers the bars on the bin edges, "left" aligns the left edge of the bars with the bin edges, and "right" aligns the right edge of the bars with the bin edges.

        stacked: bool, optional
            If True, multiple datasets are stacked on top of each other. Default is False.

        fill: bool, optional
            If True (default), the bars are filled. If False, only the edges of the bars are drawn.

        hatch: str or sequence of str, optional
            The hatch pattern to use for filling the bars. Can be a string of characters that define the hatch pattern (e.g., '/', '\\', '|', '-', '+', 'x', '.', '*'). If not provided, no hatching is applied.

        hatch_color: ColorLike or sequence of ColorLike, optional
            The color of the hatch pattern. If not provided, the default color cycle is used.

        hatch_linewidth: float or sequence of float, optional
            The line width of the hatch pattern in points. If not provided, the default line width is used.

        hatch_distance: float or sequence of float, optional
            The distance between hatch lines in points. If not provided, the default distance is used.

        label: str or sequence of str, optional
            The label(s) for the dataset(s). If not provided, no labels are assigned.
        """
        ...

    def bar(self, x: ArrayLike | float | Sequence[str], height: ArrayLike | float, width: ArrayLike | float = 0.8, bottom: ArrayLike | float = 0.0, *, align: Literal["center", "edge"] = "center", alpha: Optional[float | Sequence[float]] = ..., color: Optional[ColorLike] = None, c: Optional[ColorLike] = None, facecolor: Optional[ColorLike] = None, fc: Optional[ColorLike] = None, edgecolor: Optional[ColorLike] = None, ec: Optional[ColorLike] = None, linewidth: Optional[float] = None, lw: Optional[float] = None, tick_label: Optional[str] = None, label: Optional[str] = None, xerr: Optional[ArrayLike] = None, yerr: Optional[ArrayLike] = None, ecolor: Optional[ColorLike] = None, capsize: Optional[float] = None, hatch: Optional[str] = None, hatch_color: Optional[ColorLike] = None, hatch_linewidth: Optional[float] = None, hatch_distance: Optional[float] = None) -> Graph:
        """
        Draw a bar plot to the selected axis.

        Parameters
        ----------
        x: ArrayLike or float or sequence of str
            X coordinates or labels of the bars
        
        height: ArrayLike or float
            Heights of the bars

        width: ArrayLike or float, optional
            Widths (on x scale) of the bars (default 0.8)

        bottom: ArrayLike or float, optional
            Y coordinates of the bottom of the bars (default 0.0)

        align: {"center", "edge"}, optional
            Alignment of the bars: "center" (default) or "edge"

        alpha: float or sequence of float, optional
            Opacity of the bars

        color or c: all matplotlib color formats (without X11/xkcd), optional
            Fill color of the bars

        facecolor or fc: all matplotlib color formats (without X11/xkcd), optional
            Fill color of the bars (same as color)

        edgecolor or ec: all matplotlib color formats (without X11/xkcd), optional
            Edge color of the bars

        linewidth or lw: float, optional
            Line width of the edges in pt

        tick_label: str or list of str, optional
            Tick labels for the bars

        label: str, optional
            Legend entry for the bars

        xerr, yerr: ArrayLike or float, optional
            Error bar sizes for the bars

        ecolor: all matplotlib color formats (without X11/xkcd), optional
            Color of the error bars

        capsize: float, optional
            Size of the error bar caps in pt

        hatch: str, optional
            The hatch pattern to use for filling the bars. Can be a string of characters that define the hatch pattern (e.g., '/', '\\', '|', '-', '+', 'x', '.', '*'). If not provided, no hatching is applied.

        hatch_color: ColorLike, optional
            The color of the hatch pattern. If not provided, the default color cycle is used.

        hatch_linewidth: float, optional
            The line width of the hatch pattern in points. If not provided, the default line width is used.

        hatch_distance: float, optional
            The distance between hatch lines in points. If not provided, the default distance is used.

        """

    def barh(self, y: ArrayLike | float | Sequence[str], width: ArrayLike | float, height: ArrayLike | float = 0.8, left: ArrayLike | float = 0.0, *, align: Literal["center", "edge"] = "center", alpha: Optional[float | Sequence[float]] = ..., color: Optional[ColorLike] = None, c: Optional[ColorLike] = None, facecolor: Optional[ColorLike] = None, fc: Optional[ColorLike] = None, edgecolor: Optional[ColorLike] = None, ec: Optional[ColorLike] = None, linewidth: Optional[float] = None, lw: Optional[float] = None, tick_label: Optional[str | list[str]] = None, label: Optional[str] = None, xerr: Optional[ArrayLike] = None, yerr: Optional[ArrayLike] = None, ecolor: Optional[ColorLike] = None, capsize: Optional[float] = None, hatch: Optional[str] = None, hatch_color: Optional[ColorLike] = None, hatch_linewidth: Optional[float] = None, hatch_distance: Optional[float] = None) -> Graph:
        """
        Draw a horizontal bar plot to the selected axis.

        Parameters
        ----------
        y: ArrayLike or float or sequence of str
            Y coordinates or labels of the bars
        
        width: ArrayLike or float
            Widths (on x scale) of the bars

        height: ArrayLike or float, optional
            Heights (on y scale) of the bars (default 0.8)

        left: ArrayLike or float, optional
            X coordinates of the left side of the bars (default 0.0)

        align: {"center", "edge"}, optional
            Alignment of the bars: "center" (default) or "edge"

        alpha: float or sequence of float, optional
            Opacity of the bars

        color or c: all matplotlib color formats (without X11/xkcd), optional
            Fill color of the bars

        facecolor or fc: all matplotlib color formats (without X11/xkcd), optional
            Fill color of the bars (same as color)

        edgecolor or ec: all matplotlib color formats (without X11/xkcd), optional
            Edge color of the bars

        linewidth or lw: float, optional
            Line width of the edges in pt

        tick_label: str or list of str, optional
            Tick labels for the bars

        label: str, optional
            Legend entry for the bars

        xerr, yerr: ArrayLike or float, optional
            Error bar sizes for the bars

        ecolor: all matplotlib color formats (without X11/xkcd), optional
            Color of the error bars

        capsize: float, optional
            Size of the error bar caps in pt

        hatch: str, optional
            The hatch pattern to use for filling the bars. Can be a string of characters that define the hatch pattern (e.g., '/', '\\', '|', '-', '+', 'x', '.', '*'). If not provided, no hatching is applied.

        hatch_color: ColorLike, optional
            The color of the hatch pattern. If not provided, the default color cycle is used.

        hatch_linewidth: float, optional
            The line width of the hatch pattern in points. If not provided, the default line width is used.

        hatch_distance: float, optional
            The distance between hatch lines in points. If not provided, the default distance is used.
        """

    def grouped_bar(self, heights: dict[Any, ArrayLike] | ArrayLike, positions: ArrayLike | None = None, tick_labels: Sequence[str] | None = None, labels: Sequence[str] | None = None, group_spacing: float = 1.5, bar_spacing: float = 0.0, orientation: Literal["vertical", "horizontal"] = "vertical", alpha: Optional[Sequence[float] | float] = ..., colors: Optional[Sequence[ColorLike] | ColorLike] = ..., edgecolor: Optional[Sequence[ColorLike] | ColorLike] = ..., ec: Optional[Sequence[ColorLike] | ColorLike] = ..., facecolor: Optional[Sequence[ColorLike] | ColorLike] = ..., fc: Optional[Sequence[ColorLike] | ColorLike] = ..., linewidth: Optional[Sequence[float] |float] = ..., lw: Optional[Sequence[float] | float] = ..., linestyles: Optional[Sequence[LineStyle] | LineStyle] = ..., ls: Optional[Sequence[LineStyle] | LineStyle] = ..., hatch: Optional[Sequence[str] | str] = ..., hatch_color: Optional[Sequence[ColorLike] | ColorLike] = ..., hatch_linewidth: Optional[Sequence[float] | float] = ..., hatch_distance: Optional[Sequence[float] | float] = ...) -> Sequence[Graph]:
        """
        Draw a grouped bar plot to the selected axis.

        Parameters
        ----------
        heights: dict or ArrayLike
            Heights of the bars. If a dict is provided, keys are used as group labels and values as bar heights.

        positions: ArrayLike, optional
            Positions of the groups. If None, groups are placed at integer positions starting from 0.

        tick_labels: sequence of str, optional
            Labels for the ticks on the axis. If None, existing axis labels are used.

        labels: sequence of str, optional
            Labels for the individual bars within each group. If None, no bar labels are added.

        group_spacing: float, optional
            Spacing between groups of bars in widths of a single bar. Default is 1.5.

        bar_spacing: float, optional
            Spacing between individual bars within a group in widths of a single bar. Default is 0.0.

        orientation: {"vertical", "horizontal"}, optional
            Orientation of the bars. Default is "vertical".

        alpha: sequence of float or single float, optional
            Opacity of the bars. If a single value is provided, it is used for all bars. If a sequence is provided, opacities are cycled through the bars.

        colors, edgecolor, ec, facecolor, fc: sequence of ColorLike or single ColorLike, optional
            Colors for the bars and edges. If a single color is provided, it is used for all bars. If a sequence is provided, colors are cycled through the bars.

        linewidth or lw: sequence of float or single float, optional
            Line widths for the edges of the bars. If a single value is provided, it is used for all bars. If a sequence is provided, line widths are cycled through the bars.

        linestyles or ls: sequence of LineStyle or single LineStyle, optional
            Line styles for the edges of the bars. If a single value is provided, it is used for all bars. If a sequence is provided, line styles are cycled through the bars.

        hatch: sequence of str or single str, optional
            Hatch patterns for the bars. If a single pattern is provided, it is used for all bars. If a sequence is provided, hatch patterns are cycled through the bars.

        hatch_color: sequence of ColorLike or single ColorLike, optional
            Colors for the hatch patterns. If a single color is provided, it is used for all bars. If a sequence is provided, colors are cycled through the bars.

        hatch_linewidth: sequence of float or single float, optional
            Line widths for the hatch patterns. If a single value is provided, it is used for all bars. If a sequence is provided, line widths are cycled through the bars.

        hatch_distance: sequence of float or single float, optional
            Distances between hatch lines. If a single value is provided, it is used for all bars. If a sequence is provided, distances are cycled through the bars.
        """

    def _common_bar(self, k: ArrayLike | float, v: ArrayLike | float, thickness: ArrayLike | float = 0.8, edge: ArrayLike | float = 0.0, group_offset: float = 0.0, align: Literal["center", "edge"] = "center", color: Optional[ColorLike] = None, c: Optional[ColorLike] = None, facecolor: Optional[ColorLike] = None, fc: Optional[ColorLike] = None, edgecolor: Optional[ColorLike] = None, ec: Optional[ColorLike] = None, linewidth: Optional[float] = None, lw: Optional[float] = None, tick_label: Optional[str | list[str]] = None, label: Optional[str] = None, xerr: Optional[ArrayLike] = None, yerr: Optional[ArrayLike] = None, ecolor: Optional[ColorLike] = None, capsize: Optional[float] = None, hatch: Optional[str] = None, hatch_color: Optional[ColorLike] = None, hatch_linewidth: Optional[float] = None, hatch_distance: Optional[float] = None) -> Graph:
        ...

    def bar_label(self, container: Graph, labels: Sequence[str|float|int] | None = None, *, alpha: Optional[float] = None, color: Optional[ColorLike] = None, c: Optional[ColorLike] = None, fontsize: Optional[FontSize] = None, padding: float | None = None, fmt: str = "%g", rotation: float | Literal["vertical", "horizontal"] = 0) -> None:
        """
        Attach labels to bars in a bar container.

        Parameters
        ----------
        container: Graph
            The element of bars (return of bar/barh/element of hist) to which the labels will be attached.

        labels: sequence of str, float, or int, optional
            The labels to attach to the bars. If None, the height of each bar will be used as the label, if [], no labels will be attached.
        
        alpha: float, optional
            Opacity of the text labels

        color or c: all matplotlib color formats (without X11/xkcd), optional
            Color of the text labels: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible

        fontsize: FontSize or int, optional
            Font size of the text labels

        padding: float, optional
            Padding between the bar and the label in points. If None, a default padding is used.

        fmt: str, optional
            Format string for the labels. Default is "%g".

        rotation: float or {"vertical", "horizontal"}, optional
            Rotation of the text labels. Default is 0 (horizontal).
        """
        ...

    def stackplot(self, x: ArrayLike, *args, baseline: Literal["zero", "sym", "wiggle", "weighted_wiggle"] = "zero", labels: Optional[Sequence[str]] = ..., colors: Optional[Sequence[ColorLike] | ColorLike] = ..., alpha: Optional[float|Sequence[float]] = ..., facecolor: Optional[Sequence[ColorLike] | ColorLike] = ..., edgecolor: Optional[Sequence[ColorLike] | ColorLike] = ..., linewidth: Optional[Sequence[float] | float] = ..., linestyle: Optional[Sequence[str] | str] = ..., hatch: Optional[Sequence[str] | str] = ..., hatch_color: Optional[Sequence[ColorLike] | ColorLike] = ..., hatch_linewidth: Optional[Sequence[float] | float] = ..., hatch_distance: Optional[Sequence[float] | float] = ...) -> Sequence[Graph]:
        """
        Draw a stack plot to the selected axis.

        Parameters
        ----------
        x: ArrayLike
            X coordinates of the data points

        *args: ArrayLike
            Y coordinates of the data points for each stack (together or as separate args).

        baseline: {"zero", "sym", "wiggle", "weighted_wiggle"}, optional
            Baseline method for the stack plot. Default is "zero".

        labels: sequence of str, optional
            Labels for each stack. If not provided, no labels are added.

        colors, facecolor, edgecolor: sequence of ColorLike or single ColorLike, optional
            Colors for the stacks. If a single color is provided, it is used for all stacks. If a sequence is provided, colors are cycled through the stacks.

        alpha: float or sequence of float, optional
            Opacity of the stacks. If a single value is provided, it is used for all stacks. If a sequence is provided, opacities are cycled through the stacks.

        linewidth or lw: sequence of float or single float, optional
            Line widths for the edges of the stacks. If a single value is provided, it is used for all stacks. If a sequence is provided, line widths are cycled through the stacks.

        linestyle or ls: sequence of str or single str, optional
            Line styles for the edges of the stacks. If a single value is provided, it is used for all stacks. If a sequence is provided, line styles are cycled through the stacks.

        hatch: sequence of str or single str, optional
            Hatch patterns for the stacks. If a single pattern is provided, it is used for all stacks. If a sequence is provided, hatch patterns are cycled through the stacks.

        hatch_color: sequence of ColorLike or single ColorLike, optional
            Colors for the hatch patterns. If a single color is provided, it is used for all stacks. If a sequence is provided, colors are cycled through the stacks.

        hatch_linewidth: sequence of float or single float, optional
            Line widths for the hatch patterns. If a single value is provided, it is used for all stacks. If a sequence is provided, line widths are cycled through the stacks.

        hatch_distance: sequence of float or single float, optional
            Distances between hatch lines. If a single value is provided, it is used for all stacks. If a sequence is provided, distances are cycled through the stacks.
        """
        ...
       

    def step(self, x: ArrayLike, y: ArrayLike, *args: Any, where: Literal["pre","post","mid"] = "pre", **kwargs: Any) -> Graph:
        """
        Draw a step plot to the selected axis.

        Parameters
        ----------
        x,y : ArrayLike or float
            Datapoints

        where: {"pre", "post", "mid"}, default "pre"
            Define where the steps should be placed: before the value (pre), after the value (post), or centered on the value (mid).

        fmt: str, optional
            Style

        alpha: float, optional
            Opacity

        color or c: all matplotlib color formats (without X11/xkcd), optional
            color of line and markers: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible

        label: str, optional
            Legned entry

        linestyle or ls: str, optional
            Line style

        linewidth or lw: float, optional
            Line width in pt
        
        marker: str, optional
            Marker type

        markersize or ms: float, optional
            Mark size in pt
        """
        ...

    def ecdf(self, x: ArrayLike, weights: Optional[ArrayLike] = None, *, complementary: bool = False, orientation: Literal["vertical", "horizontal"] = "vertical", compress: bool = True, fmt: Optional[str] = ..., alpha: float = 1.0, color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ..., linestyle: Optional[LineStyle] = ..., ls: Optional[LineStyle] = ..., linewidth: Optional[float]= ..., lw: Optional[float] = ..., marker: Optional[MarkerStyle] = ..., markersize: Optional[float] = ..., ms: Optional[float] = ...,  label:Optional[str]=...) -> Graph:
        """
        Draw an empirical cumulative distribution function (ECDF) plot to the selected axis.

        Parameters
        ----------
        x: ArrayLike
            Data points for which the ECDF is computed.

        weights: ArrayLike, optional
            Weights for the data points. If provided, the ECDF will be computed using these weights.

        complementary: bool, optional
            If True, plot the complementary ECDF (1 - ECDF). Default is False.

        orientation: {"vertical", "horizontal"}, optional
            Orientation of the ECDF plot. Default is "vertical".

        compress: bool, optional
            If True, compress the ECDF to remove duplicate x values. Default is True.

        fmt: str, optional
            Style format string for the plot.

        alpha: float, optional
            Opacity of the plot.

        color or c: all matplotlib color formats (without X11/xkcd), optional
            Color of the line and markers.

        linestyle or ls: str, optional
            Line style for the ECDF plot.

        linewidth or lw: float, optional
            Line width in points for the ECDF plot.

        marker: str, optional
            Marker style for the data points in the ECDF plot.

        markersize or ms: float, optional
            Size of the markers in points.

        label: str, optional
            Legend entry for the ECDF plot.
        """
        ...

    def magnitude_spectrum(self, x: ArrayLike, *, Fs: float = 2.0, Fc: float = 0.0, window: Optional[Union[Callable, np.ndarray]] = None, pad_to: Optional[int] = None, sides: Literal["default", "onesided", "twosided"] = "default", scale: Literal["default", "linear", "dB"] = "default", fmt: Optional[str] = ..., alpha: float = 1.0, color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ..., linestyle: Optional[LineStyle] = ..., ls: Optional[LineStyle] = ..., linewidth: Optional[float]= ..., lw: Optional[float] = ..., marker: Optional[MarkerStyle] = ..., markersize: Optional[float] = ..., ms: Optional[float] = ...,  label:Optional[str]=...) -> tuple[Sequence[float], Sequence[float], Graph]:
        """
        Draw the magnitude spectrum of a signal to the selected axis.

        Parameters
        ----------
        x: ArrayLike
            Input signal for which the magnitude spectrum is computed.

        Fs: float, optional
            Sampling frequency of the input signal. Default is 2.0.

        Fc: float, optional
            Center frequency for the spectrum. Default is 0.0.

        window: Callable or ndarray, optional
            Window function to apply to the signal before computing the spectrum. If None, no windowing is applied.

        pad_to: int, optional
            Length to which the signal is zero-padded before computing the FFT. If None, no padding is applied.

        sides: {"default", "onesided", "twosided"}, optional
            Specifies whether to return a one-sided or two-sided spectrum. Default is "default".

        scale: {"default", "linear", "dB"}, optional
            Scale of the magnitude spectrum. Default is "default".

        fmt: str, optional
            Style format string for the plot.

        alpha: float, optional
            Opacity of the plot.

        color or c: all matplotlib color formats (without X11/xkcd), optional
            Color of the line and markers.

        linestyle or ls: str, optional
            Line style for the magnitude spectrum plot.

        linewidth or lw: float, optional
            Line width in points for the magnitude spectrum plot.

        marker: str, optional
            Marker style for the data points in the magnitude spectrum plot.

        markersize or ms: float, optional
            Size of the markers in points.

        label: str, optional
            Legend entry for the magnitude spectrum plot.
        """
        ...

    def phase_spectrum(self, x: ArrayLike, *, Fs: float = 2.0, Fc: float = 0.0, window: Optional[Union[Callable, np.ndarray]] = None, pad_to: Optional[int] = None, sides: Literal["default", "onesided", "twosided"] = "default", fmt: Optional[str] = ..., alpha: float = 1.0, color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ..., linestyle: Optional[LineStyle] = ..., ls: Optional[LineStyle] = ..., linewidth: Optional[float]= ..., lw: Optional[float] = ..., marker: Optional[MarkerStyle] = ..., markersize: Optional[float] = ..., ms: Optional[float] = ...,  label:Optional[str]=...) -> tuple[Sequence[float], Sequence[float], Graph]:
        """
        Draw the phase spectrum of a signal to the selected axis.

        Parameters
        ----------
        x: ArrayLike
            Input signal for which the magnitude spectrum is computed.

        Fs: float, optional
            Sampling frequency of the input signal. Default is 2.0.

        Fc: float, optional
            Center frequency for the spectrum. Default is 0.0.

        window: Callable or ndarray, optional
            Window function to apply to the signal before computing the spectrum. If None, no windowing is applied.

        pad_to: int, optional
            Length to which the signal is zero-padded before computing the FFT. If None, no padding is applied.

        sides: {"default", "onesided", "twosided"}, optional
            Specifies whether to return a one-sided or two-sided spectrum. Default is "default".

        fmt: str, optional
            Style format string for the plot.

        alpha: float, optional
            Opacity of the plot.

        color or c: all matplotlib color formats (without X11/xkcd), optional
            Color of the line and markers.

        linestyle or ls: str, optional
            Line style for the magnitude spectrum plot.

        linewidth or lw: float, optional
            Line width in points for the magnitude spectrum plot.

        marker: str, optional
            Marker style for the data points in the magnitude spectrum plot.

        markersize or ms: float, optional
            Size of the markers in points.

        label: str, optional
            Legend entry for the magnitude spectrum plot.
        """
        ...

    def angle_spectrum(self, x: ArrayLike, *, Fs: float = 2.0, Fc: float = 0.0, window: Optional[Union[Callable, np.ndarray]] = None, pad_to: Optional[int] = None, sides: Literal["default", "onesided", "twosided"] = "default", fmt: Optional[str] = ..., alpha: float = 1.0, color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ..., linestyle: Optional[LineStyle] = ..., ls: Optional[LineStyle] = ..., linewidth: Optional[float]= ..., lw: Optional[float] = ..., marker: Optional[MarkerStyle] = ..., markersize: Optional[float] = ..., ms: Optional[float] = ...,  label:Optional[str]=...) -> tuple[Sequence[float], Sequence[float], Graph]:
        """
        Draw the angle spectrum of a signal to the selected axis.

        Parameters
        ----------
        x: ArrayLike
            Input signal for which the magnitude spectrum is computed.

        Fs: float, optional
            Sampling frequency of the input signal. Default is 2.0.

        Fc: float, optional
            Center frequency for the spectrum. Default is 0.0.

        window: Callable or ndarray, optional
            Window function to apply to the signal before computing the spectrum. If None, no windowing is applied.

        pad_to: int, optional
            Length to which the signal is zero-padded before computing the FFT. If None, no padding is applied.

        sides: {"default", "onesided", "twosided"}, optional
            Specifies whether to return a one-sided or two-sided spectrum. Default is "default".

        fmt: str, optional
            Style format string for the plot.

        alpha: float, optional
            Opacity of the plot.

        color or c: all matplotlib color formats (without X11/xkcd), optional
            Color of the line and markers.

        linestyle or ls: str, optional
            Line style for the magnitude spectrum plot.

        linewidth or lw: float, optional
            Line width in points for the magnitude spectrum plot.

        marker: str, optional
            Marker style for the data points in the magnitude spectrum plot.

        markersize or ms: float, optional
            Size of the markers in points.

        label: str, optional
            Legend entry for the magnitude spectrum plot.
        """
        ...

    def specgram(self, x: ArrayLike, *, NFFT: int = 256, Fs: float = 2.0, Fc: float = 0.0, detrend: Optional[Union[str, Callable]] = None, window: Optional[Union[Callable, np.ndarray]] = None, noverlap: int = 0, pad_to: Optional[int] = None, sides: Literal["default", "onesided", "twosided"] = "default", scale_by_freq: bool = True, mode: Literal["psd", "spectrum", "magnitude", "phase", "angle"] = "psd", scale: Literal["default", "linear", "dB"] = "default", cmap: str = "viridis", **kwargs) -> tuple[ArrayLike, ArrayLike, ArrayLike, Graph]:
        """
        Draw a spectrogram to the selected axis.

        Parameters
        ----------
        x: ArrayLike
            Input signal for which the spectrogram is computed.

        NFFT: int, optional
            The number of data points used in each block for the FFT. Default is 256.

        Fs: float, optional
            Sampling frequency of the input signal. Default is 2.0.

        Fc: float, optional
            Center frequency for the spectrum. Default is 0.0.

        detrend: str or callable, optional
            Specifies how to detrend each segment. If None, no detrending is applied.

        window: Callable or ndarray, optional
            Window function to apply to each segment before computing the FFT. If None, no windowing is applied.

        noverlap: int, optional
            The number of points of overlap between segments. Default is 0.

        pad_to: int, optional
            Length to which each segment is zero-padded before computing the FFT. If None, no padding is applied.

        sides: {"default", "onesided", "twosided"}, optional
            Specifies whether to return a one-sided or two-sided spectrum. Default is "default".

        scale_by_freq: bool, optional
            If True (default), scale the power spectral density by the frequency bin width.

        mode: {"psd", "spectrum", "magnitude", "phase", "angle"}, optional
            Specifies what type of spectrum to compute. Default is "psd".

        scale: {"default", "linear", "dB"}, optional
            Scale of the spectrogram. Default is "default".

        cmap: str, optional
            Colormap for the spectrogram. Default is "viridis".

        kwargs: additional keyword arguments for imshow.
        """
        ...

    def psd(self, x: ArrayLike, *, NFFT: int = 256, Fs: float = 2.0, Fc: float = 0.0, detrend: Optional[Union[str, Callable]] = None, window: Optional[Union[Callable, np.ndarray]] = None, noverlap: int = 0, pad_to: Optional[int] = None, sides: Literal["default", "onesided", "twosided"] = "default", scale_by_freq: bool = True, fmt: Optional[str] = ..., alpha: float = 1.0, color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ..., linestyle: Optional[LineStyle] = ..., ls: Optional[LineStyle] = ..., linewidth: Optional[float]= ..., lw: Optional[float] = ..., marker: Optional[MarkerStyle] = ..., markersize: Optional[float] = ..., ms: Optional[float] = ...,  label:Optional[str]=...) -> tuple[np.ndarray, np.ndarray, Graph]:
        """
        Draw a power spectral density (PSD) plot to the selected axis.

        Parameters
        ----------
        x: ArrayLike
            Input signal for which the PSD is computed.

        NFFT: int, optional
            The number of data points used in each block for the FFT. Default is 256.

        Fs: float, optional
            Sampling frequency of the input signal. Default is 2.0.

        Fc: float, optional
            Center frequency for the spectrum. Default is 0.0.

        detrend: str or callable, optional
            Specifies how to detrend each segment. If None, no detrending is applied.

        window: Callable or ndarray, optional
            Window function to apply to each segment before computing the FFT. If None, no windowing is applied.

        noverlap: int, optional
            The number of points of overlap between segments. Default is 0.

        pad_to: int, optional
            Length to which each segment is zero-padded before computing the FFT. If None, no padding is applied.

        sides: {"default", "onesided", "twosided"}, optional
            Specifies whether to return a one-sided or two-sided spectrum. Default is "default".

        scale_by_freq: bool, optional
            If True (default), scale the power spectral density by the frequency bin width.

        fmt: str, optional
            Style format string for the plot.

        alpha: float, optional
            Opacity of the plot.

        color or c: all matplotlib color formats (without X11/xkcd), optional
            Color of the line and markers.

        linestyle or ls: str, optional
            Line style for the PSD plot.

        linewidth or lw: float, optional
            Line width in points for the PSD plot.

        marker: str, optional
            Marker style for the data points in the PSD plot.

        markersize or ms: float, optional
            Size of the markers in points.

        label: str, optional
            Legend entry for the PSD plot.
        """
        ...

    def acorr(self, x: Sequence[float|int]|ArrayLike, *, normed:bool=True, usevlines:bool=True, maxlags:int|None=None, alpha: float = 1.0, color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ..., linestyle: Optional[LineStyle] = ..., ls: Optional[LineStyle] = ..., linewidth: Optional[float]= ..., lw: Optional[float] = ..., marker: Optional[MarkerStyle] = ..., markersize: Optional[float] = ..., ms: Optional[float] = ...,  label:Optional[str]=...) -> tuple[np.ndarray, np.ndarray, Graph, Graph|None]:
        """
        Draw an autocorrelation plot to the selected axis.

        Parameters
        ----------
        x: Sequence of float or int
            Input signal for which the autocorrelation is computed.

        normed: bool, optional
            If True (default), normalize the autocorrelation by the variance of the signal.

        usevlines: bool, optional
            If True (default), use vertical lines to represent the autocorrelation values. If False, use a line plot.

        maxlags: int or None, optional
            The maximum number of lags to compute. If None (default), compute for all lags.

        alpha: float, optional
            Opacity of the plot.

        color or c: all matplotlib color formats (without X11/xkcd), optional
            Color of the line and markers.

        linestyle or ls: str, optional
            Line style for the autocorrelation plot.

        linewidth or lw: float, optional
            Line width in points for the autocorrelation plot.

        marker: str, optional
            Marker style for the data points in the autocorrelation plot.

        markersize or ms: float, optional
            Size of the markers in points.

        label: str, optional
            Legend entry for the autocorrelation plot.
        """
        ...        

    def csd(self, x: Sequence[float|int]|ArrayLike, y: Sequence[float|int]|ArrayLike, *, NFFT:int=256, Fs:float=2.0, Fc:float=0.0, detrend:Optional[Callable]=None, window:Optional[Union[Callable, np.ndarray]]=None, noverlap:int=0, pad_to:Optional[int]=None, sides:Literal["onesided", "twosided", "default"]="default", scale_by_freq:bool=True, alpha: float = 1.0, color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ..., linestyle: Optional[LineStyle] = ..., ls: Optional[LineStyle] = ..., linewidth: Optional[float]= ..., lw: Optional[float] = ..., marker: Optional[MarkerStyle] = ..., markersize: Optional[float] = ..., ms: Optional[float] = ...,  label:Optional[str]=...) -> tuple[np.ndarray, np.ndarray, Graph]:
        """
        Draw a cross-spectral density (CSD) plot to the selected axis.

        Parameters
        ----------
        x: Sequence of float or int
            First input signal for which the CSD is computed.

        y: Sequence of float or int
            Second input signal for which the CSD is computed.

        NFFT: int, optional
            The number of data points used in each block for the FFT. Default is 256.

        Fs: float, optional
            Sampling frequency of the input signals. Default is 2.0.

        Fc: float, optional
            Center frequency for the spectrum. Default is 0.0.

        detrend: callable or None, optional
            Specifies how to detrend each segment. If None, no detrending is applied.

        window: Callable or ndarray, optional
            Window function to apply to each segment before computing the FFT. If None, no windowing is applied.

        noverlap: int, optional
            The number of points of overlap between segments. Default is 0.

        pad_to: int, optional
            Length to which each segment is zero-padded before computing the FFT. If None, no padding is applied.

        sides: {"onesided", "twosided", "default"}, optional
            Specifies whether to return a one-sided or two-sided spectrum. Default is "default".

        scale_by_freq: bool, optional
            If True (default), scale the cross-spectral density by the frequency bin width.

        alpha: float, optional
            Opacity of the plot.

        color or c: all matplotlib color formats (without X11/xkcd), optional
            Color of the line and markers.

        linestyle or ls: str, optional
            Line style for the CSD plot.

        linewidth or lw: float, optional
            Line width in points for the CSD plot.

        marker: str, optional
            Marker style for the data points in the CSD plot.

        markersize or ms: float, optional
            Size of the markers in points.

        label: str, optional
            Legend entry for the CSD plot.
        """
        ...
        
    def cohere(self, x:Sequence[float|int]|ArrayLike, y:Sequence[float|int]|ArrayLike, *, NFFT:int=256, Fs:float=2.0, Fc:float=0.0, detrend:Optional[Callable]=None, window: Optional[Union[Callable, np.ndarray]]=None, noverlap:int=0, pad_to:Optional[int]=None, sides:Literal["onesided", "twosided", "default"]="default", scale_by_freq:bool=True, alpha: float = 1.0, color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ..., linestyle: Optional[LineStyle] = ..., ls: Optional[LineStyle] = ..., linewidth: Optional[float]= ..., lw: Optional[float] = ..., marker: Optional[MarkerStyle] = ..., markersize: Optional[float] = ..., ms: Optional[float] = ...,  label:Optional[str]=...) -> tuple[np.ndarray, np.ndarray, Graph]:
        """
        Draw a coherence plot to the selected axis.

        Parameters
        ----------
        x: Sequence of float or int
            First input signal for which the coherence is computed.

        y: Sequence of float or int
            Second input signal for which the coherence is computed.

        NFFT: int, optional
            The number of data points used in each block for the FFT. Default is 256.

        Fs: float, optional
            Sampling frequency of the input signals. Default is 2.0.

        Fc: float, optional
            Center frequency for the spectrum. Default is 0.0.

        detrend: callable or None, optional
            Specifies how to detrend each segment. If None, no detrending is applied.

        window: Callable or ndarray, optional
            Window function to apply to each segment before computing the FFT. If None, no windowing is applied.

        noverlap: int, optional
            The number of points of overlap between segments. Default is 0.

        pad_to: int, optional
            Length to which each segment is zero-padded before computing the FFT. If None, no padding is applied.

        sides: {"onesided", "twosided", "default"}, optional
            Specifies whether to return a one-sided or two-sided spectrum. Default is "default".

        scale_by_freq: bool, optional
            If True (default), scale the coherence by the frequency bin width.

        alpha: float, optional
            Opacity of the plot.

        color or c: all matplotlib color formats (without X11/xkcd), optional
            Color of the line and markers.

        linestyle or ls: str, optional
            Line style for the coherence plot.

        linewidth or lw: float, optional
            Line width in points for the coherence plot.

        marker: str, optional
            Marker style for the data points in the coherence plot.

        markersize or ms: float, optional
            Size of the markers in points.

        label: str, optional
            Legend entry for the coherence plot.
        """
        ...        
    
    def xcorr(self, x:Sequence[float|int]|ArrayLike, y:Sequence[float|int]|ArrayLike, *, normed:bool=True, usevlines:bool=True, maxlags:Optional[int]=None, alpha: float = 1.0, color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ..., linestyle: Optional[LineStyle] = ..., ls: Optional[LineStyle] = ..., linewidth: Optional[float]= ..., lw: Optional[float] = ..., marker: Optional[MarkerStyle] = ..., markersize: Optional[float] = ..., ms: Optional[float] = ...,  label:Optional[str]=...) -> tuple[np.ndarray, np.ndarray, Graph, Graph|None]:
        """
        Draw a cross-correlation plot to the selected axis.

        Parameters
        ----------
        x: Sequence of float or int
            First input signal for which the cross-correlation is computed.

        y: Sequence of float or int
            Second input signal for which the cross-correlation is computed.

        normed: bool, optional
            If True (default), normalize the cross-correlation by the product of the standard deviations of the signals.

        usevlines: bool, optional
            If True (default), use vertical lines to represent the cross-correlation values. If False, use a line plot.

        maxlags: int or None, optional
            The maximum number of lags to compute. If None (default), compute for all lags.

        alpha: float, optional
            Opacity of the plot.

        color or c: all matplotlib color formats (without X11/xkcd), optional
            Color of the line and markers.

        linestyle or ls: str, optional
            Line style for the coherence plot.

        linewidth or lw: float, optional
            Line width in points for the coherence plot.

        marker: str, optional
            Marker style for the data points in the coherence plot.

        markersize or ms: float, optional
            Size of the markers in points.

        label: str, optional
            Legend entry for the coherence plot.
        """
        ...             

    def pie(self, x: ArrayLike, *, explode: Optional[ArrayLike] = None, labels: Optional[Sequence[str]] = None, colors: Optional[Sequence[ColorLike]] = None, autopct: Optional[str] = None, pctdistance: float = 0.6, labeldistance: float = 1.1, radius: float = 1.0, startangle: float = 0.0, counterclock: bool = True, wedgeprops: Optional[dict] = None, rotate_labels: bool = False, normalize: bool = True, center_text: Optional[str]=...) -> Pie:
        """
        Draw a pie chart to the selected axis.

        Parameters
        ----------
        x: ArrayLike
            The wedge sizes. If not normalized, they will be normalized to sum to 1.

        explode: ArrayLike, optional
            If not None, is a sequence of fractions that specifies the fraction of the radius with which to offset each wedge.

        labels: sequence of str, optional
            A sequence of strings providing the labels for each wedge.

        colors: sequence of ColorLike, optional
            A sequence of colors for the wedges. If not provided, the default color cycle is used.

        autopct: str, optional
            A string or function used to label the wedges with their numeric value. If None (default), no labels are drawn.

        pctdistance: float, optional
            The ratio between the center of each pie slice and the start of the text generated by autopct. Default is 0.6.

        labeldistance: float, optional
            The radial distance at which the pie labels are drawn (relative to pie radius). Default is 1.1.

        radius: float, optional
            The radius of the pie chart in cm on paper. Default is 1.0.

        startangle: float, optional
            The starting angle of the pie chart in degrees. Default is 0.0.

        counterclock: bool, optional
            If True (default), draw wedges counterclockwise. If False, draw wedges clockwise.

        wedgeprops: dict, optional
            A dictionary of properties for the wedges, for now, only width (relative to radius) is supported, which allows to make donut or nested charts.

        rotate_labels: bool, optional
            If True, rotate each label to be parallel to its corresponding wedge. Default is False.

        normalize: bool, optional
            If True (default), normalize x so that it sums to 1.

        center_text: str, optional
            If provided, this text will be drawn at the center of the pie chart.
        """
        ...

    def pie_label(self, container: Pie, labels: Sequence[str], *, distance: float = 0.6, rotate: bool = False) -> None:
        """
        Attach labels to wedges in a pie chart.

        Parameters
        ----------
        container: Pie
            The element of wedges (return of pie) to which the labels will be attached.

        labels: sequence of str
            The labels to attach to the wedges.

        distance: float, optional
            The radial distance at which the pie labels are drawn (relative to pie radius). Default is 0.6.

        rotate: bool, optional
            If True, rotate each label to be parallel to its corresponding wedge. Default is False.
        """
        ...

    def eventplot(self, positions: ArrayLike, *, orientation: Literal["horizontal", "vertical"]="horizontal", lineoffsets:float|ArrayLike=1, linelengths:float|ArrayLike=1, linewidths:None|float|ArrayLike=None, colors:None|ColorLike|Sequence[ColorLike]=None, alpha:None|float|Sequence[float]=None, linestyles:LineStyle|Sequence[LineStyle]="solid", color:Optional[ColorLike]=..., c:Optional[ColorLike]=..., linestyle:Optional[LineStyle]=..., ls:Optional[LineStyle]=..., linewidth:Optional[float]=..., lw:Optional[float]=..., label:Optional[str]=...) -> list[Graph]:
        """
        Draw an event plot to the selected axis.

        Parameters
        ----------
        positions: ArrayLike
            The positions of the events along the axis.

        orientation: {"horizontal", "vertical"}, optional
            The orientation of the event plot. Default is "horizontal".

        lineoffsets: float or ArrayLike, optional
            The offsets of the lines from the axis. If a single float is provided, all lines will have the same offset. If an array is provided, each line can have a different offset.

        linelengths: float or ArrayLike, optional
            The lengths of the lines. If a single float is provided, all lines will have the same length. If an array is provided, each line can have a different length.

        linewidths: float or ArrayLike, optional
            The widths of the lines. If a single float is provided, all lines will have the same width. If an array is provided, each line can have a different width.

        colors: ColorLike or list of ColorLike, optional
            The colors of the lines. If a single color is provided, all lines will have the same color. If a list is provided, each line can have a different color.

        alpha: float or sequence of float, optional
            The opacity of the lines. If a single float is provided, all lines will have the same opacity. If a sequence is provided, each line can have a different opacity.

        linestyles: LineStyle or sequence of LineStyle, optional
            The styles of the lines. If a single style is provided, all lines will have the same style. If a sequence is provided, each line can have a different style.

        color or c: all matplotlib color formats (without X11/xkcd), optional
            Color of line and markers.

        linestyle or ls: str, optional
            Line style for the event plot.

        linewidth or lw: float, optional
            Line width in points for the event plot.

        label: str, optional
            Legend entry for the event plot.
        """
        ...

    def bxp(self, bxpstats: list[dict[str, Any]], positions: list[float|int]|None=None, *, widths:float|ArrayLike=0.5, orientation: Literal["vertical", "horizontal"]="vertical", showcaps:bool=True, showbox:bool=True, showfliers:bool=True, showmeans:bool=False, boxprops:dict[str, Any]|None=None, whiskerprops:dict[str, Any]|None=None, flierprops:dict[str, Any]|None=None, medianprops:dict[str, Any]|None=None, meanprops:dict[str, Any]|None=None, capwidths:float|ArrayLike|None=None, tex_settings:dict[str, Any] = {}) -> list[Graph]:
        """
        Draw a box-and-whisker plot to the selected axis.

        Parameters
        ----------
        bxpstats: list of dict
            A list of dictionaries containing the statistics for each boxplot. Each dictionary should contain the following keys:
                - 'med': The median value.
                - 'q1': The first quartile (25th percentile).
                - 'q3': The third quartile (75th percentile).
                - 'whislo': The lower whisker position.
                - 'whishi': The upper whisker position.
                - 'fliers': A list of outlier values.
                - 'mean': The mean value (optional).
        
        positions: list of float or int, optional
            The positions of the boxes on the axis. If None, boxes are placed at integer positions starting from 1.

        widths: float or ArrayLike, optional
            The width of the boxes. If a single float is provided, all boxes will have the same width. If an array is provided, each box can have a different width.

        orientation: {"vertical", "horizontal"}, optional
            The orientation of the boxplots. Default is "vertical".

        showcaps: bool, optional
            If True (default), draw the caps on the whiskers.

        showbox: bool, optional
            If True (default), draw the boxes.

        showfliers: bool, optional
            If True (default), draw the outliers.

        showmeans: bool, optional
            If True, draw the means. Default is False.

        boxprops: dict, optional
            A dictionary of properties for the boxes. Can include 'facecolor', 'edgecolor', 'linewidth', etc.

        whiskerprops: dict, optional
            A dictionary of properties for the whiskers. Can include 'color', 'linewidth', etc.

        flierprops: dict, optional
            A dictionary of properties for the fliers (outliers). Can include 'marker', 'color', 'markersize', etc.
        
        medianprops: dict, optional
            A dictionary of properties for the median line. Can include 'color', 'linewidth', etc.

        meanprops: dict, optional
            A dictionary of properties for the mean marker. Can include 'marker', other properties like color are not yet supported.

        capwidths: float or ArrayLike, optional
            The width of the caps on the whiskers. If a single float is provided, all caps will have the same width. If an array is provided, each cap can have a different width.

        tex_settings: dict, optional
            A dictionary of direct settings for TeX rendering.
        """
        ...

    def boxplot(self, x: ArrayLike|Sequence[ArrayLike] | Sequence[Sequence[float|int]], *, sym: str|None=None, orientation:Literal["vertical", "horizontal"]="vertical", whis:float=1.5, positions: ArrayLike | None=None, widths: float | ArrayLike=0.5, usermedians: ArrayLike | None=None, showmeans:bool=False, showcaps:bool=True, showbox:bool=True, showfliers:bool=True, boxprops:dict[str, Any]|None=None, tick_labels:dict[str, Any]|Sequence[str]|None=None, flierprops:dict[str, Any]|None=None, medianprops:dict[str, Any]|None=None, meanprops:dict[str, Any]|None=None, whiskerprops:dict[str, Any]|None=None, manage_ticks:bool=True, capwidths:float | ArrayLike | None=None, autorange:bool=True) -> list[Graph]:
        """
        Draw a box-and-whisker plot to the selected axis.

        Parameters
        ----------
        x: ArrayLike or sequence of sequences
            The data to be plotted. Can be a single array or a sequence of arrays for multiple boxplots.

        sym: str or None, optional
            The symbol for outliers. If None, no outliers are drawn.

        orientation: {"vertical", "horizontal"}, optional
            The orientation of the boxplots. Default is "vertical".

        whis: float, optional
            The whisker length as a proportion of the interquartile range. Default is 1.5.

        positions: ArrayLike, optional
            The positions of the boxes on the axis. If None, boxes are placed at integer positions starting from 1.

        widths: float or ArrayLike, optional
            The width of the boxes. If a single float is provided, all boxes will have the same width. If an array is provided, each box can have a different width.

        usermedians: ArrayLike, optional
            User-defined median values for the boxes. If provided, these values will be used instead of computing the medians from the data.

        showmeans: bool, optional
            If True, draw the means. Default is False.

        showcaps: bool, optional
            If True (default), draw the caps on the whiskers.

        showbox: bool, optional
            If True (default), draw the boxes.

        showfliers: bool, optional
            If True (default), draw the outliers.

        boxprops: dict, optional
            A dictionary of properties for the boxes. Can include 'facecolor', 'edgecolor', 'linewidth', etc.

        tick_labels: dict or sequence of str, optional
            A dictionary of properties for the tick labels. Can include 'fontsize', 'rotation', etc.

        flierprops: dict, optional
            A dictionary of properties for the fliers (outliers). Can include 'marker', 'color', 'markersize', etc.
        
        medianprops: dict, optional
            A dictionary of properties for the median line. Can include 'color', 'linewidth', etc.

        meanprops: dict, optional
            A dictionary of properties for the mean marker. Can include 'marker', other properties like color are not yet supported.

        whiskerprops: dict, optional
            A dictionary of properties for the whiskers. Can include 'color', 'linewidth', etc.

        manage_ticks: bool, optional
            If True (default), automatically manage the ticks on the axis (if tick_labels is not None, ticks will be renamed accordingly).

        capwidths: float or ArrayLike, optional
            The width of the caps on the whiskers. If a single float is provided, all caps will have the same width. If an array is provided, each cap can have a different width.

        autorange: bool, optional
            If True (default), automatically adjust the axis limits to fit the boxplots.
        """
        ...

    def violin(self, vpstats: list[dict[str, Any]], positions:ArrayLike|None=None, *, orientation:Literal["vertical", "horizontal"]="vertical", widths:float|ArrayLike=0.5, showmeans:bool=False, showextrema:bool=True, showmedians:bool=False, side:Literal["low", "high", "both"]="both", facecolor:ColorLike|Sequence[ColorLike]|None=None, linecolor:ColorLike|Sequence[ColorLike]|None=None) -> list[Graph]:
        """
        Draw a violin plot to the selected axis.

        Parameters
        ----------
        vpstats: list of dict
            A list of dictionaries containing the statistics for each violin plot. Each dictionary may contain the following keys:
                - 'coords': The coordinates of the violin shape (mandatory).
                - 'vals': The values corresponding to the coordinates (mandatory).
                - 'mean': The mean value (optional).
                - 'median': The median value (optional).
                - 'min': The minimum value (optional).
                - 'max': The maximum value (optional).
                - 'qantiles': A list of quantile values (optional).
        
        positions: list of float or int, optional
            The positions of the violins on the axis. If None, violins are placed at integer positions starting from 1.

        widths: float or list of float, optional
            The width of the violins. If a single float is provided, all violins will have the same width. If a list is provided, each violin can have a different width.

        orientation: {"vertical", "horizontal"}, optional
            The orientation of the violin plots. Default is "vertical".

        showmeans: bool, optional
            If True, draw the means. Default is False.

        showextrema: bool, optional
            If True (default), draw the extrema (min and max) of the violins.

        showmedians: bool, optional
            If True, draw the medians of the violins. Default is False.

        side: {"low", "high", "both"}, optional
            Which side of the violin to draw. Default is "both".

        facecolor: ColorLike or sequence of ColorLike, optional
            The fill color of the violins. If a single color is provided, it is used for all violins. If a sequence is provided, colors are cycled through the violins.

        linecolor: ColorLike or sequence of ColorLike, optional
            The edge color of the violins. If a single color is provided, it is used for all violins. If a sequence is provided, colors are cycled through the violins.
        """
        ...

    def violinplot(self, dataset: ArrayLike|Sequence[ArrayLike]| Sequence[Sequence[float|int]], positions: ArrayLike | None =None, *, orientation:Literal["vertical", "horizontal"]="vertical", widths:float | ArrayLike=0.5, showmeans:bool=False, showextrema:bool=True, showmedians:bool=False, quantiles: Sequence[Sequence[int|float]|None]|None=None, points:int=100, bw_method:Literal["scott", "silverman"]="scott", side:Literal["low", "high", "both"]="both", facecolor:ColorLike|Sequence[ColorLike]|None=None, linecolor:ColorLike|Sequence[ColorLike]|None=None) -> Sequence[Graph]:
        """
        Draw a violin plot to the selected axis.

        Parameters
        ----------
        dataset: ArrayLike or sequence of sequences
            The data to be plotted. Can be a single array or a sequence of arrays for multiple violin plots.

        positions: ArrayLike, optional
            The positions of the violins on the axis. If None, violins are placed at integer positions starting from 1.

        widths: float or ArrayLike, optional
            The width of the violins. If a single float is provided, all violins will have the same width. If an array is provided, each violin can have a different width.

        orientation: {"vertical", "horizontal"}, optional
            The orientation of the violin plots. Default is "vertical".

        showmeans: bool, optional
            If True, draw the means. Default is False.

        showextrema: bool, optional
            If True (default), draw the extrema (min and max) of the violins.

        showmedians: bool, optional
            If True, draw the medians of the violins. Default is False.

        quantiles: sequence of sequences or None, optional
            A sequence of quantile values for each violin. If None, no quantiles are drawn. Note that the length of sequence must match the number of violins, and each inner sequence may contain the quantile values for the corresponding violin or None.

        points: int, optional
            The number of points to use for estimating the kernel density. Default is 100.

        bw_method: {"scott", "silverman"}, optional
            The method to use for bandwidth selection in kernel density estimation. Default is "scott".

        side: {"low", "high", "both"}, optional
            Which side of the violin to draw. Default is "both".

        facecolor: ColorLike or sequence of ColorLike, optional
            The fill color of the violins. If a single color is provided, it is used for all violins. If a sequence is provided, colors are cycled through the violins.

        linecolor: ColorLike or sequence of ColorLike, optional
            The edge color of the violins. If a single color is provided, it is used for all violins. If a sequence is provided, colors are cycled through the violins.
        """
        ...

    def axvline(self, x:float, ymin:float=0, ymax:float=1, alpha:Optional[float] = ..., color:Optional[ColorLike] = ..., c:Optional[ColorLike] = ..., linestyle:Optional[str] = ..., ls:Optional[str] = ..., linewidth:Optional[float] = ..., label:Optional[str] = ...) -> Graph:
        """
        Draw a vertical line to the selected axis at given x coordinate.
        
        Parameters
        ----------
        x: float
            X coordinate of the line(s)
        
        ymin, ymax: float, optional
            Y relative coordinate of the lower and upper end of the line
        
        alpha: float, optional
            Opacity

        color or c: all matplotlib color formats (without X11/xkcd), optional
            color of line: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible

        linestyle or ls: str, optional
            Line style

        linewidth or lw: float, optional
            Line width in pt

        label: str, optional
            Legend entry
        """
        ...

    def axhline(self, y:float, xmin:float=0, xmax:float=1, alpha:Optional[float] = ..., color:Optional[ColorLike] = ..., c:Optional[ColorLike] = ..., linestyle:Optional[str] = ..., ls:Optional[str] = ..., linewidth:Optional[float] = ..., label:Optional[str] = ...) -> Graph:
        """
        Draw a horizontal line to the selected axis at given y coordinate.
        
        Parameters
        ----------
        y: float
            Y coordinate of the line(s)
        
        xmin, xmax: float, optional
            X relative coordinate of the left and right end of the line
        
        alpha: float, optional
            Opacity

        color or c: all matplotlib color formats (without X11/xkcd), optional
            color of line: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible

        linestyle or ls: str, optional
            Line style

        linewidth or lw: float, optional
            Line width in pt

        label: str, optional
            Legend entry
        """
        ...

    def axvspan(self, xmin:float, xmax:float, ymin:float=0, ymax:float=1, alpha:Optional[float] = ..., color:Optional[ColorLike] = ..., c:Optional[ColorLike] = ..., label:Optional[str] = ..., hatch:Optional[str] = ..., hatch_color:Optional[ColorLike] = ..., hatch_linewidth:Optional[float] = ..., hatch_distance:Optional[float] = ...) -> Graph:
        """
        Draw a background vertical span to the selected axis between given x coordinates.

        Parameters
        ----------
        xmin, xmax: float
            X coordinates of the left and right end of the span
        
        ymin, ymax: float, optional
            Y relative coordinate of the lower and upper end of the span
        
        alpha: float, optional
            Opacity

        color or c: all matplotlib color formats (without X11/xkcd), optional
            color of line: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible

        label: str, optional
            Legend entry

        hatch: str, optional
            The hatch pattern to use for filling the bars. Can be a string of characters that define the hatch pattern (e.g., '/', '\\', '|', '-', '+', 'x', '.', '*'). If not provided, no hatching is applied.

        hatch_color: ColorLike, optional
            The color of the hatch pattern. If not provided, the default color cycle is used.

        hatch_linewidth: float, optional
            The line width of the hatch pattern in points. If not provided, the default line width is used.

        hatch_distance: float, optional
            The distance between hatch lines in points. If not provided, the default distance is used.
        """
        ...

    def axhspan(self, ymin:float, ymax:float, xmin:float=0, xmax:float=1, alpha:Optional[float] = ..., color:Optional[ColorLike] = ..., c:Optional[ColorLike] = ..., label:Optional[str] = ..., hatch:Optional[str] = ..., hatch_color:Optional[ColorLike] = ..., hatch_linewidth:Optional[float] = ..., hatch_distance:Optional[float] = ...) -> Graph:
        """
        Draw a background horizontal span to the selected axis between given y coordinates.

        Parameters
        ----------
        ymin, ymax: float
            Y coordinates of the lower and upper end of the span
        
        xmin, xmax: float, optional
            X relative coordinate of the left and right end of the span
        
        alpha: float, optional
            Opacity

        color or c: all matplotlib color formats (without X11/xkcd), optional
            color of line: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible

        label: str, optional
            Legend entry
        
        hatch: str, optional
            The hatch pattern to use for filling the bars. Can be a string of characters that define the hatch pattern (e.g., '/', '\\', '|', '-', '+', 'x', '.', '*'). If not provided, no hatching is applied.

        hatch_color: ColorLike, optional
            The color of the hatch pattern. If not provided, the default color cycle is used.

        hatch_linewidth: float, optional
            The line width of the hatch pattern in points. If not provided, the default line width is used.

        hatch_distance: float, optional
            The distance between hatch lines in points. If not provided, the default distance is used.
        
        """
        ...

    def magnify(self, x_p: float, y_p: float, x_m: float, y_m: float, zoom: float, size: float, **kwargs) -> None:
        """
        Add a spyviewer to the selected axis.

        Parameters
        ----------
        x_p, y_p: float
            Spy point coordinates in axis units

        x_m, y_m: float
            Spy view coordinates in cm

        zoom: float
            Spy zoom

        size: float
            Spy viewer size in cm

        shape: {"circle"}, optional
            Spy shape, default square

        connect: bool, optional
            Connect spy point and view with a line, default False
        """
        ...
    
    def set_ylabel(self, label: str, fontsize: Optional[FontSize] = ..., color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ..., loc: Literal["top", "center", "bottom"] = ..., rotation: Literal["vertical", "horizontal"]|float|int|None = ...) -> None: 
        """
        Set y-axis label.

        Parameters
        ----------
        label: str
            Label text

        fontsize: float, optional
            Font size of label

        color or c: all matplotlib color formats (without X11/xkcd), optional
            Color of label: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible

        loc: {"top", "center", "bottom"}, optional
            Location of label, default center

        rotation: {"vertical", "horizontal"}, int or float, optional
            Rotation of label, default vertical. Angle in degrees from default position.
        """
        ...
    def set_ylim(self, *args: Any, bottom: Optional[float] = ..., top: Optional[float] = ...) -> None: 
        """
        Set y-axis limit(-s). Set as tuple or as kwargs (top, bottom).

        """
        ...
    def set_yscale(self, *args: Any, base: Optional[float] = ...) -> None:
        """
        Set y-axis scale (to log).
        """
        ...
    def set_yticks(self, *ticks: ArrayLike, labels: Optional[Sequence[str]] = ..., scaled: Optional[bool] = ..., fontsize: Optional[FontSize] = ..., color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ..., rotation: Optional[float|int]= ..., ha: Optional[Literal["left", "center", "right"]] = ..., horizontalalignment: Optional[Literal["left", "center", "right"]] = ..., va: Optional[Literal["top", "center", "bottom"]] = ..., verticalalignment: Optional[Literal["top", "center", "bottom"]] = ...) -> None: 
        """
        Set y-axis ticks and their labels.

        Parameters
        ----------
        ticks: ArrayLike
            Tick positions

        labels: sequence of str, optional
            Tick labels, if not provided, the tick positions are used as labels

        scaled: bool, optional
            If False, automatic tick labels will be written without scale factor (e.g., 1e-3). If unchanged, LateX default is used.

        fontsize: FontSize or int, optional
            Font size of tick labels

        color or c: all matplotlib color formats (without X11/xkcd), optional
            Color of tick labels: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible

        rotation: float or int, optional
            Rotation of tick labels in degrees

        ha or horizontalalignment: {"left", "center", "right"}, optional
            Horizontal alignment of tick labels, default "center"

        va or verticalalignment: {"top", "center", "bottom"}, optional
            Vertical alignment of tick labels, default "center"
        """
        ...
    def set_yticklabels(self, *labels: Sequence[str], fontsize: Optional[FontSize] = ..., color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ..., rotation: Optional[float|int]= ..., ha: Optional[Literal["left", "center", "right"]] = ..., horizontalalignment: Optional[Literal["left", "center", "right"]] = ..., va: Optional[Literal["top", "center", "bottom"]] = ..., verticalalignment: Optional[Literal["top", "center", "bottom"]] = ...) -> None: 
        """
        Set y-axis tick labels.

        Parameters
        ----------
        labels: sequence of str
            Tick labels

        fontsize: FontSize or int, optional
            Font size of tick labels

        color or c: all matplotlib color formats (without X11/xkcd), optional
            Color of tick labels: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible

        rotation: float or int, optional
            Rotation of tick labels in degrees

        ha or horizontalalignment: {"left", "center", "right"}, optional
            Horizontal alignment of tick labels, default "center"

        va or verticalalignment: {"top", "center", "bottom"}, optional
            Vertical alignment of tick labels, default "center"
        """
        ...

    def set_xlabel(self, label: str, fontsize: Optional[FontSize] = ..., color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ..., loc: Optional[Literal["left", "center", "right"]] = ..., rotation: Optional[Literal["vertical", "horizontal"]]|float|int|None = ...) -> None: 
        """
        Set x-axis label.

        Parameters
        ----------
        label: str
            Label text

        fontsize: FontSize or float, optional
            Font size of the label

        color or c: all matplotlib color formats (without X11/xkcd), optional
            Text color: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible

        loc: {"left", "center", "right"}, optional
            Label location, default "center"

        rotation: {"vertical", "horizontal"}, int or float, optional
            Rotation of label, default horizontal. Angle in degrees from default position.
        """
        ...
    def set_title(self, title: str, fontsize: Optional[FontSize] = ..., color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ..., loc: Optional[Literal["left", "center", "right"]] = ..., pad: float = 6, y: float = 1.0) -> None: 
        """
        Set plot title.

        Parameters
        ----------
        title: str
            Title text

        fontsize: FontSize or float, optional
            Font size of the title

        color or c: all matplotlib color formats (without X11/xkcd), optional
            Text color: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible

        loc: {"left", "center", "right"}, optional
            Title location, default "center"
        
        pad: float, optional
            Padding between title and axes in pt, default 6

        y: float, optional
            Vertical position of the title in relative axes coordinates (0 bottom, 1 top), default 1.0
        """
        ...
    def grid(self, visible: bool = True, which: Literal["major","minor","both"] = "major", alpha: float = 1.0, color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ..., linestyle: Optional[LineStyle] = ..., ls: Optional[LineStyle] = ..., linewidth: Optional[float]= ..., lw: Optional[float] = ...) -> None: 
        """
        Set grid.

        Parameters
        ----------
        visible: bool, default True
            Show grid
        which: {"major", "minor", "both"}, default "major"
            Grid selector
        alpha: float, optional
            Opacity
        color or c: all matplotlib color formats (without X11/xkcd), optional
            Grid color: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible
        linestyle or ls: str, optional
            Grid line style
        linewidth or lw: float, optional
            Grid line width in pt
        """
        ...
    def set_minorticks_num(self, num: int) -> None:
        """
        Set number of minor ticks between major ticks.
        
        Parameters
        ----------
        num: int
            Number of minor ticks between major ticks.
        """
        ...
    def set_xlim(self, *args: Any, left: Optional[float] = ..., right: Optional[float] = ...) -> None: 
        """
        Set x-axis limit(-s). Set as tuple or as kwargs (left, right).

        """
        ...
    def set_xscale(self, *args: Any, base: Optional[float] = ...) -> None: 
        """
        Set x-axis scale (to log).
        """
        ...
    def set_xticks(self, *ticks: ArrayLike, labels: Optional[Sequence[str]] = ..., scaled: Optional[bool] = ..., fontsize: Optional[FontSize] = ..., color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ..., rotation: Optional[float|int]= ..., ha: Optional[Literal["left", "center", "right"]] = ..., horizontalalignment: Optional[Literal["left", "center", "right"]] = ..., va: Optional[Literal["top", "center", "bottom"]] = ..., verticalalignment: Optional[Literal["top", "center", "bottom"]] = ...) -> None: 
        """
        Set x-axis ticks and their labels.

        Parameters
        ----------
        ticks: ArrayLike
            Positions of the ticks on the x-axis.

        labels: sequence of str, optional
            Labels for the ticks. If not provided, the tick positions will be used as labels.

        scaled: bool, optional
            If False, automatic tick labels will be written without scale factor (e.g., 1e-3). If unchanged, LaTeX default is used.

        fontsize: FontSize, optional
            Font size of the tick labels.

        color or c: all matplotlib color formats (without X11/xkcd), optional
            Color of the tick labels: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible

        rotation: float or int, optional
            Rotation of the tick labels in degrees.

        ha or horizontalalignment: {"left", "center", "right"}, optional
            Horizontal alignment of the tick labels.

        va or verticalalignment: {"top", "center", "bottom"}, optional
            Vertical alignment of the tick labels.
        """
        ...
    def set_xticklabels(self, *labels: Sequence[str], fontsize: Optional[FontSize] = ..., color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ..., rotation: Optional[float|int]= ..., ha: Optional[Literal["left", "center", "right"]] = ..., horizontalalignment: Optional[Literal["left", "center", "right"]] = ..., va: Optional[Literal["top", "center", "bottom"]] = ..., verticalalignment: Optional[Literal["top", "center", "bottom"]] = ...) -> None: 
        """
        Set x-axis tick labels.

        Parameters
        ----------
        labels: sequence of str
            Labels for the ticks.

        fontsize: FontSize, optional
            Font size of the tick labels.

        color or c: all matplotlib color formats (without X11/xkcd), optional
            Color of the tick labels: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible

        rotation: float or int, optional
            Rotation of the tick labels in degrees.

        ha or horizontalalignment: {"left", "center", "right"}, optional
            Horizontal alignment of the tick labels.

        va or verticalalignment: {"top", "center", "bottom"}, optional
            Vertical alignment of the tick labels.
        """
        ...


    def tick_params(self, axis: Literal["x", "y", "both"] = "both", colors: Optional[ColorLike] = ..., color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ..., labelcolor: Optional[ColorLike] = ..., labelsize: Optional[Literal["xx-small", "x-small", "small", "medium", "large", "x-large", "xx-large"] | int] = ..., direction: Optional[Literal["in", "out", "inout"]] = "in", top: Optional[bool] = True, bottom: Optional[bool] = True, left: Optional[bool] = True, right: Optional[bool] = True, labelbottom: Optional[bool] = True, labeltop: Optional[bool] = True) -> None:
        """
        Set tick parameters.

        Parameters
        ----------
        axis: {"x", "y", "both"}, optional
            Axis to apply the parameters to, default "both"

        colors: all matplotlib color formats (without X11/xkcd), optional
            Color of ticks and tick labels: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible

        color or c: all matplotlib color formats (without X11/xkcd), optional
            Color of ticks: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible

        labelcolor: all matplotlib color formats (without X11/xkcd), optional
            Color of tick labels: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible

        labelsize: FontSize or int, optional
            Font size of tick labels

        direction: {"in", "out", "inout"}, optional
            Direction of ticks, default "in"

        top, bottom, left, right: bool, optional
            Whether to draw ticks on the respective side of the axis, default True for all sides

        labelbottom, labeltop: bool, optional
            Available to turn off tick labels on left(y)/bottom(x) axis
        """
        ...
        
    def legend(self, *args: Any, loc: Optional[Union[int,Literal["upper right", "upper left", "lower left", "lower right", "right", "center left", "center right", "lower center", "upper center", "center"],Tuple[float,float]]] = ..., facecolor: Optional[ColorLike] = ..., edgecolor: Optional[ColorLike] = ..., labelcolor: Optional[ColorLike] = ..., frameon: Optional[bool] = ..., anchor: Optional[Literal["north", "south", "east", "west", "center", "north west", "north east", "south west", "south east"]] = ..., fontsize: Optional[Literal["xx-small", "x-small", "small", "medium", "large", "x-large", "xx-large"] | int] = ..., ncols: Optional[int] = 1, reverse: Optional[bool] = False) -> None:
        """
        Show legend for the selected axis. Despite arguments requires at least one plotted element on the axis (not necesarily with label) to show up (LaTeX does not allow legend on empty axis).

        Parameters
        ----------
        *args:
            - single arg: list/tuple, optional: list of labels to assign to axis elements (in given order assigned to plotted elements in the order of plotting). If label is used on any of the elements, the original label is overwritten.
            - two args: list/tuple, optional: element, label - assign labels to plots (use references of plots which are returned in plot commands). In case that a plot already has a label, both will be displayed. This is the only option to merge the legend entries for double-axis (twinx) plots.
            
        loc: int, str or tuple, optional
            Location of legend (as in matplotlib: 1 - upper right, 2 - upper left, ... or with tuple of relative coordinates).

        ncols: int, optional: number of columns in legend, default 1

        facecolor, edgecolor, labelcolor: all matplotlib color formats (without X11/xkcd), optional
            Color of legend box, edge and text, respectively"

        fontsize: FontSize or int, optional
            Font size of legend text

        anchor: {"north", "south", "east", "west", "center", "north west", "north east", "south west", "south east"}, optional
            Anchor of legend box, default "north east" (for custom loc)

        reverse: bool, optional
            Reverse order of legend entries, default False
        """
        ...
    def set(self, **kwargs) -> None:
        """
        Set parameter (lims, labels, ticks, ticklabels, title)
        """
        ...

    def set_axis_off(self) -> None:
        """
        Turn off axis (no ticks, no labels, no frame)
        """
        ...

    def _add_legend_entries(self) -> str: ...
    def _content_tex(self, filename: str) -> str: ...
    def _get_hard_range(self, which: Literal["xmin","xmax","ymin","ymax"]) -> Tuple[float,str]: ...
    def _get_range(self, which: Literal["xmin","xmax","ymin","ymax"]) -> Tuple[float, bool,str]: ...
    def _get_limit(self, which: Literal["xmin","xmax","ymin","ymax"]) -> Tuple[float,bool,str]: ...
    def _set_range(self, which: Literal["xmin","xmax","ymin","ymax"], value: Union[float, int]): ...
    def _num_points(self) -> list[int]: ...
    def _add_col(self, r: float, g: float, b: float) -> None: ...
    def _update_axis_options(self, k: str, v: dict | str) -> None: ...
    def _not_hidable(self) -> None: ...
    
class Axes(BaseAxes):
    def __init__(self, nrows: int, ncols: int, index: int, fig: Any, projection: Literal["normal", "polar", "smith"] = "normal") -> None: ...

    def contourf(self, *args: Any, levels: Optional[Sequence[float]] = None, cmap: Optional[str] = None, colors: Optional[Sequence[ColorLike]] = None, vmin: Optional[float] = None, vmax: Optional[float] = None, alpha: float = 1.0) -> Graph:
        """
        Draw a filled contour plot to the selected axis. Will be drawn using matplotlib and used as input image in tex.
        
        Parameters
        ----------
        args : ArrayLike
            Datapoints for contour plot, (X, Y, Z) or (Z) for grid (thus 1 or 3 args).

        levels: int or sequence of float, optional
            Number of contour levels to draw or list of level values. If not provided, but colors is set, it will match the length, otherwise it will be set to a value of 7 or less.

        cmap: str, optional
            Colormap name for lines, if colors is not provided.

        colors: sequence of ColorLike, optional
            List of colors for lines. If provided, it will override cmap. It will pair with levels if provided.

        vmin, vmax: float, optional
            Normalization values, if not set, they will be set to the min and max of Z.

        alpha: float, optional
            Opacity
        """
        ...

    def matshow(self, Z, cmap: Optional[str] = None, vmin: Optional[float] = None, vmax: Optional[float] = None, alpha: float = 1.0, extent: Optional[tuple[float, float, float, float]] = None, origin: Optional[Literal["upper", "lower"]] = None, labels: bool = False, label_color: Optional[ColorLike] = None, label_size: Optional[FontSize] = None, **kwargs) -> tuple[Any, str, float, float]:
        """
        Draw a matrix plot to the selected axis. For small enough matrices (TikzConfig.MAX_POINTS_PER_ELEMENT) tex the code will be pure tex, for bigger, matplotlib will be used and image will be input for tex. Labels are possible only for small enough matrices (which makes sense, since text on large matrices is too small to be practical). Return may be used to initialize Colorbar().
        
        Parameters
        ----------
        Z : ArrayLike
            The matrix data to be displayed.

        cmap : str, optional
            Colormap name for the matrix.

        vmin, vmax : float, optional
            Normalization values for the colormap. If not set, they will be set to the min and max of Z.

        alpha : float, optional
            Opacity of the matrix plot.

        extent : tuple of float, optional
            The bounding box in data coordinates that the image will fill. Format: (left, right, bottom, top).

        origin : {"upper", "lower"}, optional
            Place the [0,0] index of the array in the upper left or lower left corner of the axes.

        labels : bool, optional
            Whether to display the values of the matrix elements as text labels on the plot. Default is False. Ignored for large matrices.

        label_color : ColorLike, optional
            Color of the text labels. Default is black. Ignored for large matrices.

        label_size : FontSize, optional
            Font size of the text labels. Default is medium. Ignored for large matrices.

        **kwargs:
            Additional keyword arguments passed to matplotlib's imshow function.
        """
        ...

    def loglog(self, x: ArrayLike = ..., y: ArrayLike = ..., base: Optional[float] = 10,  fmt: Optional[str] = ...,*, alpha: float = 1.0, color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ...,
             linestyle: Optional[LineStyle] = ..., ls: Optional[LineStyle] = ..., linewidth: Optional[float]= ..., lw: Optional[float] = ...,
             marker: Optional[MarkerStyle] = ..., markersize: Optional[float] = ..., ms: Optional[float] = ...) -> Graph:
        """
        Draw a general plot to the selected axis and change the current axis into log mode.

        Parameters
        ----------
        x,y : ArrayLike or float
            Datapoints

        base: float, optional
            Log basis, default 10

        fmt: str, optional
            Style

        alpha: float, optional
            Opacity

        color or c: all matplotlib color formats (without X11/xkcd), optional
            color of line and markers: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible

        label: str, optional
            Legned entry

        linestyle or ls: str, optional
            Line style

        linewidth or lw: float, optional
            Line width in pt
        
        marker: str, optional
            Marker type

        markersize or ms: float, optional
            Mark size in pt
        """
        ...
    def semilogx(self, x: ArrayLike = ..., y: ArrayLike = ..., base: Optional[float] = 10,  fmt: Optional[str] = ...,*, alpha: float = 1.0, color: Optional[ColorLike] = ..., c: Optional[ColorLike] = ...,
             linestyle: Optional[LineStyle] = ..., ls: Optional[LineStyle] = ..., linewidth: Optional[float]= ..., lw: Optional[float] = ...,
             marker: Optional[MarkerStyle] = ..., markersize: Optional[float] = ..., ms: Optional[float] = ...) -> Graph:
        """
        Draw a general plot to the selected axis and change the current x-axis into log mode.

        Parameters
        ----------
        x,y : ArrayLike or float
            Datapoints

        base: float, optional
            Log basis, default 10

        fmt: str, optional
            Style

        alpha: float, optional
            Opacity

        color or c: all matplotlib color formats (without X11/xkcd), optional
            color of line and markers: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible

        label: str, optional
            Legned entry

        linestyle or ls: str, optional
            Line style

        linewidth or lw: float, optional
            Line width in pt
        
        marker: str, optional
            Marker type

        markersize or ms: float, optional
            Mark size in pt
        """
        ...
    def imshow(self, *args: Any, cmap: Optional[str] = ..., **kwargs: Any) -> Tuple[Any, str, float, float]: 
        """
        Draw image to the selected axis from array. Uses matplotlib imshow() to export to PDF, then inputs the image to the axis. Return may be used to initialize Colorbar().
        """
        ...

    def hist2d(self, x: ArrayLike, y: ArrayLike, bins: ArrayLike|int|Tuple[ArrayLike, ArrayLike]=10, range: Optional[Sequence[Sequence[float]]]=None, density: bool=False, weights: Optional[ArrayLike]=None, cmap: Optional[str]=None, alpha: float=1.0, cmin: Optional[float]=None, cmax: Optional[float]=None, vmin: Optional[float]=None, vmax: Optional[float]=None) -> Tuple[ArrayLike, ArrayLike, ArrayLike, Any]:
        """
        Draw a 2D histogram to the selected axis.

        Parameters
        ----------
        x: ArrayLike
            x coordinates of the data points

        y: ArrayLike
            y coordinates of the data points

        bins: int or sequence of int, optional
            Number of bins or bin edges for the histogram. If an integer is provided, it defines the    number of equal-width bins in the given range (10 by default). If a sequence is provided, it   defines the bin edges.

        range: sequence of sequence of float, optional
            The lower and upper range for the bins. If not provided, the range is automatically     determined from the data.

        density: bool, optional
            If True, the histogram is normalized to form a probability density. Default is False.

        weights: ArrayLike, optional
            Weights for each data point. If provided, the histogram will be computed using these weights.

        cmap: str, optional
            Colormap for the histogram. If not provided, the default colormap is used.

        alpha: float, optional
            Opacity of the histogram. Default is 1.0.

        cmin: float, optional
            Minimum value for color scaling. If not provided, it is determined from the data.

        cmax: float, optional
            Maximum value for color scaling. If not provided, it is determined from the data.

        vmin: float, optional
            Minimum value for normalization. If not provided, it is determined from the data.

        vmax: float, optional
            Maximum value for normalization. If not provided, it is determined from the data.
        """
        ...


    def twinx(self) -> "Secondary": 
        """
        Initialize secondary y-axis.
        """
        ...
    def set_facecolor(self, color: ColorLike) -> None:
        """
        Set axis background color.

        Parameters
        ----------
        color: all matplotlib color formats (without X11/xkcd)
            Background color of axis: RGB/RGBA (tuple), HEX (str), grayscale (float), single-char (str), name (str), default cycle ("CX", X int), none for invisible
        """
        ...
    def inset_axes(self, position: Literal["above", "below", "left", "right"], relsize: float = 1.0, sharex: bool = False, sharey: bool = False) -> Axes:
        """
        Create an inset axis within the current axis. This method is implemented a bit different than matplotlib's.

        Parameters
        ----------
        position: {"above", "below", "left", "right"}
            Position of the inset axis relative to the current axis.

        relsize: float, optional
            Relative size of the inset axis compared to the current axis (height if insetting above/below or width if insetting left/right). Default is 1.0

        sharex, sharey: bool, optional
            If True, the inset axis will share the x-axis or y-axis with the current axis. If the current axis was initialized using subplots with shared axes this will be respected (if in row/column/etc as set). Default is False.
        """
        ...
    
    def _export_imshow(self, *args: Any, **kwargs: Any) -> str: ...
    def _axis_options_string(self) -> Tuple[dict[int,str], str, str]: ...
    def _parse_entry(self, k: str, v: Any) -> str: ...
    def _margins(self) -> tuple[float, float, float, float]: ...
    def _simulate_margins(self) -> tuple[float, float, float, float, float, float]: ...
    def _get_row(self) -> int: ...
    def _get_col(self) -> int: ...
    def _update_size(self, w: float|None, h: float|None) -> None: ...
    def _get_nrows(self) -> int: ...
    def _get_ncols(self) -> int: ...
    def _get_defcol(self, index: int) -> int: ...
    def _show_colorbar(self, cbar: Colorbar, cbar_s: str, horizontal: bool = ...) -> None: ...
    def _get_index(self) -> int: ...
    def _to_tex(self, filename: str, single: bool) -> tuple[list[str], list[str]]: ...
    def _new_pos(self, nrows: int, ncols: int, index: int) -> None: ...
    def _style_defaults(self) -> None: ...
    def _extend_axis(self, width: float, height: float) -> None: ...
    def _update_placeholder_size(self, width: float, height: float) -> None: ...

    
class Secondary(BaseAxes):
    def __init__(self, primary: Axes) -> None: ...
    def _axis_options_string(self) -> dict[int,str]: ...
    def _padding(self) -> float: ...
    def _get_defcol(self, index: int) -> int: ...
    def _get_index(self) -> int: ...
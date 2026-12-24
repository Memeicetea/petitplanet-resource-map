using System;
using System.Windows;
using System.Windows.Interop;
using Screen = System.Windows.Forms.Screen;
using System.Windows.Controls;
using System.Windows.Media;

namespace ResourceMapLauncher
{
    /// <summary>
    /// The window's root Border is clipped to its rounded shape so child content
    /// follows the corners. Clipping also cuts the root border stroke at the
    /// corners, leaving a visible gap. Draw the stroke on an unclipped sibling
    /// frame instead, so all corners keep their full outline.
    /// </summary>
    internal static class WindowFrame
    {
        public static void AddRoundedFrame(Window window, Border root, string? borderResourceKey = null)
        {
            if (window.Content != root) return;

            var frame = new Border
            {
                CornerRadius = root.CornerRadius,
                BorderThickness = root.BorderThickness,
                IsHitTestVisible = false,
                SnapsToDevicePixels = true,
                Background = Brushes.Transparent
            };
            if (!string.IsNullOrEmpty(borderResourceKey))
                frame.SetResourceReference(Border.BorderBrushProperty, borderResourceKey);
            else
                frame.BorderBrush = root.BorderBrush;

            root.BorderBrush = Brushes.Transparent;

            var grid = new Grid();
            window.Content = null;
            grid.Children.Add(root);
            grid.Children.Add(frame);
            window.Content = grid;
            if (window is MainWindow)
            {
                window.StateChanged += (_, __) => frame.CornerRadius = root.CornerRadius;
                window.SourceInitialized += (_, __) =>
                {
                    var area = WorkArea(window);
                    window.MinWidth = Math.Min(510, area.Width);
                    window.MinHeight = Math.Min(380, area.Height);
                    window.Width = Math.Min(window.Width, area.Width);
                    window.Height = Math.Min(window.Height, area.Height);
                };
            }
            else FitDialog(window, grid);
        }

        private static Size WorkArea(Window window)
        {
            var screen = Screen.FromHandle(new WindowInteropHelper(window).Handle);
            var dpi = VisualTreeHelper.GetDpi(window);
            return new Size(Math.Max(1, screen.WorkingArea.Width / dpi.DpiScaleX - 16),
                            Math.Max(1, screen.WorkingArea.Height / dpi.DpiScaleY - 16));
        }

        // Keep dialogs inside the monitor's usable area. Lists can relinquish
        // height to their scroll viewers before shrinking text or controls.
        public static void FitDialog(Window window, FrameworkElement content)
        {
            double width = window.Width, height = window.Height;
            void Fit()
            {
                var area = WorkArea(window);
                double scale = Math.Min(1, area.Width / width);
                if (!double.IsNaN(height))
                {
                    bool scrollable = window is CodexWindow || window is RecipeWindow ||
                                      window is AnnouncementWindow || window is SettingsWindow ||
                                      window is DetailWindow;
                    double minHeight = scrollable ? Math.Min(520, height) : height;
                    scale = Math.Min(scale, area.Height / minHeight);
                    window.Height = Math.Min(area.Height, height * scale);
                }
                window.MaxHeight = area.Height;
                window.Width = width * scale;
                content.LayoutTransform = new ScaleTransform(scale, scale);
            }
            window.SourceInitialized += (_, __) => Fit();
            window.DpiChanged += (_, __) => window.Dispatcher.BeginInvoke(new Action(Fit));
        }
    }
}

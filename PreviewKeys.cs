using System;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Windows;
using System.Windows.Forms;
using System.Windows.Interop;

namespace QuickLook.Plugin.SqliteViewer
{
    // QuickLook 4.6 dispatches these shortcuts before WebView2 can cancel a DOM event.
    // Scope the existing managed dispatcher to the active preview. No new OS hook.
    internal sealed class PreviewKeys : IDisposable
    {
        private const int Control = 1, Navigation = 2, Dismiss = 4;
        private readonly Window _window;
        private readonly IntPtr _handle;
        private readonly object _source;
        private readonly Handler _down, _up;
        private int _held;
        public int Mode { get; set; }

        [DllImport("user32.dll")]
        private static extern IntPtr GetForegroundWindow();

        public static PreviewKeys Attach(Window window)
        {
            var assembly = window?.GetType().Assembly;
            if (assembly?.GetName().Name != "QuickLook") return null;
            // Bind only if the running host has the exact pair of expected subscribers.
            // Never instantiate a dispatcher or change the host's list of shortcuts.
            const BindingFlags flags = BindingFlags.NonPublic | BindingFlags.Instance;
            var type = assembly.GetType("QuickLook.KeystrokeDispatcher");
            var dispatcher = type?.GetField("_instance", BindingFlags.NonPublic | BindingFlags.Static)?.GetValue(null);
            var source = dispatcher == null ? null : type.GetField("_hook", flags)?.GetValue(dispatcher);
            if (source == null) return null;
            var down = Handler.Find(source, dispatcher, "KeyDown");
            var up = Handler.Find(source, dispatcher, "KeyUp");
            if (down == null || up == null) return null;
            return new PreviewKeys(window, source, down, up);
        }

        private PreviewKeys(Window window, object source, Handler down, Handler up)
        {
            _window = window;
            _handle = new WindowInteropHelper(window).Handle;
            _source = source;
            _down = down;
            _up = up;
            _window.Activated += Activate;
            _window.Deactivated += Deactivate;
            if (_window.IsActive) Activate(null, EventArgs.Empty);
        }

        private void Activate(object sender, EventArgs args)
        {
            _down.Replace(_source, OnDown);
            _up.Replace(_source, OnUp);
        }

        private void Deactivate(object sender, EventArgs args)
        {
            _held = 0;
            _down.Restore(_source);
            _up.Restore(_source);
        }

        internal static int Shortcut(Keys key)
        {
            switch (key)
            {
                case Keys.Space: return 1;
                case Keys.Enter: return 2;
                case Keys.Escape: return 4;
                case Keys.Left: return 8;
                case Keys.Right: return 16;
                case Keys.Up: return 32;
                case Keys.Down: return 64;
                default: return 0;
            }
        }

        internal static bool IsLocal(Keys key, int mode)
        {
            if (key == Keys.Escape) return (mode & Dismiss) != 0;
            if (key == Keys.Space || key == Keys.Enter) return (mode & Control) != 0;
            return Shortcut(key) != 0 && (mode & Navigation) != 0;
        }

        private void OnDown(object sender, KeyEventArgs e)
        {
            int key = Shortcut(e.KeyCode);
            if (key != 0 && (IsLocal(e.KeyCode, Mode) || (_held & key) != 0)
                && _handle != IntPtr.Zero && GetForegroundWindow() == _handle)
            {
                _held |= key;
                return;
            }
            _down.Original(sender, e);
        }

        private void OnUp(object sender, KeyEventArgs e)
        {
            // Escape can close a popup on key-down. QuickLook acts on key-up.
            int key = Shortcut(e.KeyCode);
            if ((_held & key) != 0) { _held &= ~key; return; }
            _up.Original(sender, e);
        }

        public void Dispose()
        {
            _window.Activated -= Activate;
            _window.Deactivated -= Deactivate;
            Deactivate(null, EventArgs.Empty);
        }

        private sealed class Handler
        {
            private readonly MethodInfo _add, _remove;
            private KeyEventHandler _replacement;
            public readonly KeyEventHandler Original;

            private Handler(EventInfo info, KeyEventHandler original)
            {
                _add = info.GetAddMethod(true);
                _remove = info.GetRemoveMethod(true);
                Original = original;
            }

            public static Handler Find(object source, object target, string name)
            {
                var type = source.GetType();
                const BindingFlags flags = BindingFlags.Instance | BindingFlags.NonPublic;
                var info = type.GetEvent(name, flags);
                if (info?.EventHandlerType != typeof(KeyEventHandler) || info.GetAddMethod(true) == null || info.GetRemoveMethod(true) == null)
                    return null;
                var handlers = type.GetField(name, flags)?.GetValue(source) as KeyEventHandler;
                if (handlers == null) return null;
                foreach (KeyEventHandler handler in handlers.GetInvocationList())
                    if (handler.Target == target && handler.Method.Name == name + "EventHandler")
                        return new Handler(info, handler);
                return null;
            }

            public void Replace(object source, KeyEventHandler callback)
            {
                if (_replacement != null) return;
                _remove.Invoke(source, new object[] { Original });
                _add.Invoke(source, new object[] { callback });
                _replacement = callback;
            }

            public void Restore(object source)
            {
                if (_replacement == null) return;
                _remove.Invoke(source, new object[] { _replacement });
                _add.Invoke(source, new object[] { Original });
                _replacement = null;
            }
        }
    }
}

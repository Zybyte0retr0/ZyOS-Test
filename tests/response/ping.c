// Query the event loop of an already mapped Xwayland client owned by the benchmark.
#include <X11/Xlib.h>
#include <X11/Xatom.h>
#include <X11/Xutil.h>
#include <stdlib.h>
#include <unistd.h>
#include <time.h>
#include <stdio.h>

static Display *dpy;
static int ignored(Display *d, XErrorEvent *event) {
    (void)d;
    (void)event;  // A splash can disappear between the list and attribute queries.
    return 0;
}
static unsigned long *property(Window w, Atom key, Atom expected, unsigned long *n) {
    unsigned char *data = NULL;
    unsigned long rest;
    int width;
    Atom type;
    *n = 0;
    if (XGetWindowProperty(dpy, w, key, 0, 1024, False, expected, &type,
                           &width, n, &rest, &data) == Success &&
        width == 32 && type == expected) return (unsigned long *)data;
    XFree(data);
    *n = 0;
    return NULL;
}
// Read client pixels, excluding the frame. Require variation beyond an empty
// background, including high contrast details such as text, glyphs or icons.
static int painted(Window w, Window root) {
    XWindowAttributes a;
    int x, y;
    Window child;
    if (!XGetWindowAttributes(dpy, w, &a) || a.map_state != IsViewable ||
        a.width < 160 || a.height < 100 ||
        !XTranslateCoordinates(dpy, w, root, 0, 0, &x, &y, &child)) return 0;
    int left = x < 0 ? -x : 0, top = y < 0 ? -y : 0;
    int right = DisplayWidth(dpy, DefaultScreen(dpy)) - x;
    int bottom = DisplayHeight(dpy, DefaultScreen(dpy)) - y;
    if (right > a.width) right = a.width;
    if (bottom > a.height) bottom = a.height;
    if (right - left < 160 || bottom - top < 100) return 0;
    XImage *img = XGetImage(dpy, w, left, top, right-left, bottom-top, AllPlanes, ZPixmap);
    if (!img) return 0;
    int edges = 0;
    for (int j = 8; j < img->height - 8 && edges < 32; j += 3) {
        int prev = -1;
        for (int i = 8; i < img->width - 8; i += 3) {
            unsigned long px = XGetPixel(img, i, j);
            int brightness = ((px >> 16) & 255) + ((px >> 8) & 255) + (px & 255);
            if (prev >= 0 && abs(brightness - prev) > 100) ++edges;
            prev = brightness;
        }
    }
    XDestroyImage(img);
    return edges >= 32;
}
int main(int argc, char **argv) {
    if (argc != 2 || getuid() == 0) return 2;
    unsigned long pid = strtoul(argv[1], NULL, 10);
    alarm(15);
    dpy = XOpenDisplay(NULL);
    if (!dpy || !pid) return 2;
    XSetErrorHandler(ignored);
    Window root = DefaultRootWindow(dpy);
    // Qt xcb sends its reply to StructureNotifyMask on the root, while
    // Chromium uses SubstructureNotifyMask. Neither needs us to act as WM.
    XSelectInput(dpy, root, StructureNotifyMask | SubstructureNotifyMask);
    Atom list = XInternAtom(dpy, "_NET_CLIENT_LIST", False);
    Atom owner = XInternAtom(dpy, "_NET_WM_PID", False);
    Atom protocols = XInternAtom(dpy, "WM_PROTOCOLS", False);
    Atom ping = XInternAtom(dpy, "_NET_WM_PING", False);
    Atom kind = XInternAtom(dpy, "_NET_WM_WINDOW_TYPE", False);
    Atom normal = XInternAtom(dpy, "_NET_WM_WINDOW_TYPE_NORMAL", False);
    Window target = None;
    while (!target) {
        unsigned long count;
        Window *all = property(root, list, XA_WINDOW, &count);
        for (unsigned long i = 0; i < count; i++) {
            unsigned long n;
            unsigned long *ids = property(all[i], owner, XA_CARDINAL, &n);
            int ours = n && ids[0] == pid;
            XFree(ids);
            if (!ours) continue;
            Atom *types = property(all[i], kind, XA_ATOM, &n);
            int match = n == 0 || types[0] == normal;
            XFree(types);
            if (match && painted(all[i], root)) { target = all[i]; break; }
        }
        XFree(all);
        if (!target) usleep(10000);
    }
    // EWMH requires an X server timestamp, not the guest monotonic clock.
    Window clock = XCreateSimpleWindow(dpy, root, 0, 0, 1, 1, 0, 0, 0);
    XSelectInput(dpy, clock, PropertyChangeMask);
    XChangeProperty(dpy, clock, owner, XA_CARDINAL, 32, PropModeReplace,
                    (unsigned char *)&pid, 1);
    XEvent stamp;
    XWindowEvent(dpy, clock, PropertyChangeMask, &stamp);
    Time token = stamp.xproperty.time;
    XDestroyWindow(dpy, clock);
    XEvent msg = {0};
    msg.xclient.type = ClientMessage;
    msg.xclient.window = target;
    msg.xclient.message_type = protocols;
    msg.xclient.format = 32;
    msg.xclient.data.l[0] = ping;
    msg.xclient.data.l[1] = token;
    msg.xclient.data.l[2] = target;
    XSendEvent(dpy, target, False, NoEventMask, &msg);
    for (;;) {
        XEvent e;
        XNextEvent(dpy, &e);
        if (e.type == ClientMessage && e.xclient.window == root &&
            e.xclient.message_type == protocols && (Atom)e.xclient.data.l[0] == ping &&
            (unsigned int)e.xclient.data.l[1] == token && (Window)e.xclient.data.l[2] == target) {
            if (!painted(target, root)) return 3;
            msg.xclient.data.l[0] = XInternAtom(dpy, "WM_DELETE_WINDOW", False);
            msg.xclient.data.l[1] = CurrentTime;
            XSendEvent(dpy, target, False, NoEventMask, &msg);
            XCloseDisplay(dpy);
            return 0;
        }
    }
}

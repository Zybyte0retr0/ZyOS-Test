"""Test the installed XKB data, without typing, attaching a device or changing the host."""
import ctypes as C
from pathlib import Path
import unittest
from xml.etree import ElementTree

lib = C.CDLL('libxkbcommon.so.0')
U, P, S = C.c_uint32, C.c_void_p, C.c_char_p


class Names(C.Structure):
    _fields_ = [(field, S) for field in ('rules', 'model', 'layout', 'variant', 'options')]


def function(name, ret, *args):
    fn = getattr(lib, 'xkb_' + name)
    fn.argtypes = args
    fn.restype = ret
    return fn


class Layout(unittest.TestCase):
    def test_layout_br(self):
        registry = ElementTree.parse(Path('/usr/share/X11/xkb/rules/evdev.xml'))
        models = {node.text for node in registry.findall('modelList/model/configItem/name')}
        print('abnt2 como modelo separado no catálogo:', 'abnt2' in models)
        self.assertIn('pc105', models)
        ctx = function('context_new', P, U)(0)
        self.assertTrue(ctx)
        self.addCleanup(function('context_unref', None, P), ctx)
        for model in (b'pc105', b'abnt2'):
            with self.subTest(model=model):
                names = Names(b'evdev', model, b'br', b'', b'')
                keymap = function('keymap_new_from_names', P, P, C.POINTER(Names), U)(ctx, C.byref(names), 0)
                self.assertTrue(keymap)
                self.addCleanup(function('keymap_unref', None, P), keymap)
                for key, chars in [(b'AB11', '/?°'), (b'AC10', 'çÇ'), (b'AE01', '1!'), (b'AE02', '2@')]:
                    code = function('keymap_key_by_name', U, P, S)(keymap, key)
                    self.assertNotEqual(code, 0xffffffff)
                    for level, char in enumerate(chars):
                        symbols = C.POINTER(U)()
                        count = function('keymap_key_get_syms_by_level', C.c_int, P, U, U, U,
                                         C.POINTER(C.POINTER(U)))(keymap, code, 0, level, C.byref(symbols))
                        self.assertEqual(count, 1, (key, level))
                        self.assertEqual(function('keysym_to_utf32', U, U)(symbols[0]), ord(char), (key, level))


if __name__ == '__main__':
    unittest.main()

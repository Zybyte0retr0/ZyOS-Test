#pragma once
#include "core.h"

void serial_init(void);
extern bool keyboard_ok, mouse_ok;
bool arena_inside(uintptr_t start, uintptr_t bytes);
bool arena_overlaps(uintptr_t start, uintptr_t bytes);
// Apenas o último estágio escreve sobre o painel já visível.
extern unsigned *boot_overlay;
extern unsigned boot_pitch;

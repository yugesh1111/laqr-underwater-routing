/*
 * Faster memory for laqr-sim: more than half of a run's time went into malloc and free, because ns-3's UAN channel copies
 * a small delay profile for every receiver of every packet. This file replaces operator new and delete with free lists of
 * small blocks (one set per thread). It changes no result: check_mechanisms.sh and the byte comparison in docs/35 cover it.
 * Build without this file to use the system allocator.
 */
#include <cstddef>
#include <cstdint>
#include <cstdlib>
#include <new>

namespace
{
constexpr std::size_t HEAD = 16;       // keeps blocks aligned to 16 bytes; holds the size class
constexpr std::size_t CLASSES = 65;    // 16, 32, ... 1024 bytes; class 0 = system malloc
constexpr std::size_t CHUNK = 1 << 20; // bytes taken from the system at a time

struct Free
{
    Free* next;
};

thread_local Free* g_free[CLASSES];
thread_local char* g_at = nullptr;
thread_local std::size_t g_left = 0;

void*
Take(std::size_t n)
{
    std::size_t c = (n + 15) / 16;
    c = c == 0 ? 1 : c;
    if (c >= CLASSES)
    {
        char* p = static_cast<char*>(std::malloc(n + HEAD));
        if (!p)
        {
            return nullptr;
        }
        *reinterpret_cast<std::uint64_t*>(p) = 0;
        return p + HEAD;
    }
    if (Free* f = g_free[c])
    {
        g_free[c] = f->next;
        return f;
    }
    std::size_t need = c * 16 + HEAD;
    if (g_left < need)
    {
        g_at = static_cast<char*>(std::malloc(CHUNK));
        if (!g_at)
        {
            g_left = 0;
            return nullptr;
        }
        g_left = CHUNK;
    }
    char* p = g_at;
    g_at += need;
    g_left -= need;
    *reinterpret_cast<std::uint64_t*>(p) = c;
    return p + HEAD;
}

void
Give(void* q)
{
    if (!q)
    {
        return;
    }
    char* p = static_cast<char*>(q) - HEAD;
    std::uint64_t c = *reinterpret_cast<std::uint64_t*>(p);
    if (c == 0)
    {
        std::free(p);
        return;
    }
    auto f = static_cast<Free*>(q);
    f->next = g_free[c];
    g_free[c] = f;
}
} // namespace

void*
operator new(std::size_t n)
{
    void* p = Take(n);
    if (!p)
    {
        throw std::bad_alloc();
    }
    return p;
}

void*
operator new[](std::size_t n)
{
    return operator new(n);
}

void*
operator new(std::size_t n, const std::nothrow_t&) noexcept
{
    return Take(n);
}

void*
operator new[](std::size_t n, const std::nothrow_t&) noexcept
{
    return Take(n);
}

void
operator delete(void* p) noexcept
{
    Give(p);
}

void
operator delete[](void* p) noexcept
{
    Give(p);
}

void
operator delete(void* p, std::size_t) noexcept
{
    Give(p);
}

void
operator delete[](void* p, std::size_t) noexcept
{
    Give(p);
}

void
operator delete(void* p, const std::nothrow_t&) noexcept
{
    Give(p);
}

void
operator delete[](void* p, const std::nothrow_t&) noexcept
{
    Give(p);
}

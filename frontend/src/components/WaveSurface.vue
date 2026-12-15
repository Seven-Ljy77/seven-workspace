<script setup lang="ts">
    import { onMounted, onUnmounted, useTemplateRef } from 'vue'

    const surface = useTemplateRef<HTMLCanvasElement>('surface')
    const lights = Array.from({ length: 45 }, (_, index) => ({
        x: ((index * 137) % 61 - 30) * 10,
        row: (index * 37 % 31) * 3 - 46,
        phase: index * 2.4
    }))

    function draw(ctx: CanvasRenderingContext2D, time: number, compact: boolean) {
        ctx.clearRect(-360, -225, 720, 450)
        const phase = Math.sin(time * .32) * .42
        const ripple = Math.sin(time * .48) * .5
        function height(x: number, row: number) {
            return row * 2.3 - x * .1
                + 86 * Math.sin(x * .012 + row * .042 + phase) * Math.exp(-x * x / 96000)
                + 24 * Math.cos(x * .023 - row * .055 + ripple)
        }

        ctx.lineWidth = compact ? 1.2 : .76
        for (let row = -46; row <= 46; row += compact ? 2 : 1) {
            const opacity = .07 + .56 * Math.exp(-((row + 9) ** 2) / 390)
            ctx.strokeStyle = `rgba(49,125,230,${opacity})`
            ctx.beginPath()
            for (let x = -360; x <= 360; x += 5)
                ctx.lineTo(x, height(x, row))
            ctx.stroke()
        }

        ctx.lineWidth = compact ? .9 : .56
        ctx.strokeStyle = '#599ffd30'
        ctx.fillStyle = '#67baff87'
        for (let x = -350; x <= 350; x += compact ? 20 : 10) {
            ctx.beginPath()
            for (let row = -46; row <= 46; row += 3) {
                const y = height(x, row)
                ctx.lineTo(x, y)
                ctx.fillRect(x - .7, y - .7, 1.4, 1.4)
            }
            ctx.stroke()
        }

        ctx.save()
        ctx.shadowColor = '#409cff'
        ctx.shadowBlur = 8
        ctx.fillStyle = '#a7e8ff'
        for (const light of lights) {
            ctx.globalAlpha = .7 + .3 * Math.sin(time * 1.25 + light.phase)
            ctx.beginPath()
            ctx.arc(light.x, height(light.x, light.row), 1.65, 0, Math.PI * 2)
            ctx.fill()
        }
        ctx.restore()
    }

    let dispose: (() => void) | undefined
    onMounted(() => {
        const canvas = surface.value!
        const ctx = canvas.getContext('2d')
        if (!ctx) return

        const reduced = window.matchMedia('(prefers-reduced-motion: reduce)')
        let visible = false
        let compact = false
        let frame = 0
        let lastDraw = 0
        let elapsed = 0

        function animate(now: number) {
            if (now - lastDraw >= (compact ? 50 : 40)) {
                elapsed += Math.min(now - lastDraw, 100) / 1000
                lastDraw = now
                draw(ctx!, elapsed, compact)
            }
            frame = requestAnimationFrame(animate)
        }

        function updateMotion() {
            cancelAnimationFrame(frame)
            if (visible && !reduced.matches && !document.hidden) {
                lastDraw = performance.now()
                frame = requestAnimationFrame(animate)
            }
        }

        const resize = new ResizeObserver(() => {
            compact = canvas.clientWidth < 500
            const scale = Math.min(2, window.devicePixelRatio * 1.5)
            canvas.width = Math.round(canvas.clientWidth * scale)
            canvas.height = Math.round(canvas.clientHeight * scale)
            ctx.setTransform(canvas.width / 720, 0, 0, canvas.height / 450,
                canvas.width / 2, canvas.height / 2)
            ctx.globalCompositeOperation = 'lighter'
            draw(ctx, elapsed, compact)
        })
        const visibility = new IntersectionObserver(([entry]) => {
            visible = !!entry?.isIntersecting
            updateMotion()
        })
        resize.observe(canvas)
        visibility.observe(canvas)
        reduced.addEventListener('change', updateMotion)
        document.addEventListener('visibilitychange', updateMotion)
        dispose = () => {
            cancelAnimationFrame(frame)
            resize.disconnect()
            visibility.disconnect()
            reduced.removeEventListener('change', updateMotion)
            document.removeEventListener('visibilitychange', updateMotion)
        }
    })
    onUnmounted(() => dispose?.())
</script>

<template>
    <canvas ref="surface" aria-hidden="true"></canvas>
</template>

<style lang="css" scoped>
    canvas {
        position: absolute;
        right: max(-7%, -5vw);
        width: 63%;
        height: 100%;
        z-index: -1;
        pointer-events: none;
        background: radial-gradient(ellipse closest-side, #236beb39, transparent);
        filter: var(--wave-filter);
        mix-blend-mode: var(--wave-blend);
        mask-image: radial-gradient(ellipse closest-side, black 59%, transparent);
    }
    @media (max-width: 48rem) {
        canvas {
            position: relative;
            right: auto;
            width: min(108%, 30rem);
            height: auto;
            aspect-ratio: 8 / 5;
            margin-block: 1rem;
        }
    }
</style>

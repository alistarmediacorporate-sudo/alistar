import React from 'react';
import {
	AbsoluteFill,
	Audio,
	Img,
	OffthreadVideo,
	Sequence,
	interpolate,
	spring,
	staticFile,
	useCurrentFrame,
	useVideoConfig,
	Easing,
} from 'remotion';

export const FPS = 30;
export const DURATION = Math.round(31.5 * FPS);

// Voiceover starts at OFF seconds; all timings below are absolute seconds.
const OFF = 0.4;
const vo = (t: number) => t + OFF;
const f = (sec: number) => Math.round(sec * FPS);

const GREEN = '#1A382C';
const GREEN_DEEP = '#0E2219';
const AMBER = '#FFB547';
const FONT = 'Inter, "Inter Display", sans-serif';

const ease = Easing.bezier(0.22, 1, 0.36, 1);

// ---------- helpers ----------

const useAppear = (atSec: number, dur = 0.45) => {
	const frame = useCurrentFrame();
	return interpolate(frame, [f(atSec), f(atSec + dur)], [0, 1], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
		easing: ease,
	});
};

const usePop = (atSec: number) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	return spring({frame: frame - f(atSec), fps, config: {damping: 13, stiffness: 180}});
};

// Scene wrapper: fades in over 6 frames; local time is relative to scene start.
const Scene: React.FC<{from: number; to: number; children: React.ReactNode}> = ({
	from,
	to,
	children,
}) => (
	<Sequence from={f(from)} durationInFrames={f(to) - f(from)}>
		<SceneFade>{children}</SceneFade>
	</Sequence>
);

const SceneFade: React.FC<{children: React.ReactNode}> = ({children}) => {
	const frame = useCurrentFrame();
	const o = interpolate(frame, [0, 6], [0, 1], {extrapolateRight: 'clamp'});
	return <AbsoluteFill style={{opacity: o}}>{children}</AbsoluteFill>;
};

// Ken Burns on a photo, cover-fit, zoom toward a focal point.
const Photo: React.FC<{
	src: string;
	origin: string;
	from: number;
	to: number;
	durSec: number;
	filter?: string;
}> = ({src, origin, from, to, durSec, filter}) => {
	const frame = useCurrentFrame();
	const s = interpolate(frame, [0, f(durSec)], [from, to], {
		extrapolateRight: 'clamp',
		easing: Easing.inOut(Easing.sin),
	});
	return (
		<AbsoluteFill style={{overflow: 'hidden'}}>
			<Img
				src={staticFile(src)}
				style={{
					width: '100%',
					height: '100%',
					objectFit: 'cover',
					transform: `scale(${s})`,
					transformOrigin: origin,
					filter,
				}}
			/>
		</AbsoluteFill>
	);
};

const Vignette: React.FC<{strength?: number}> = ({strength = 0.75}) => (
	<AbsoluteFill
		style={{
			background: `radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 35%, rgba(0,0,0,${strength}) 100%)`,
		}}
	/>
);

const GreenBg: React.FC = () => (
	<AbsoluteFill
		style={{
			background: `radial-gradient(ellipse at 50% 42%, #24503F 0%, ${GREEN} 45%, ${GREEN_DEEP} 100%)`,
		}}
	/>
);

// Big uppercase word that collapses from wide tracking.
const BigWord: React.FC<{
	text: string;
	at: number; // local seconds
	y: number;
	size?: number;
	color?: string;
}> = ({text, at, y, size = 140, color = '#fff'}) => {
	const p = useAppear(at, 0.6);
	return (
		<div
			style={{
				position: 'absolute',
				top: y,
				left: 0,
				right: 0,
				textAlign: 'center',
				fontFamily: FONT,
				fontWeight: 900,
				fontSize: size,
				lineHeight: 1,
				color,
				letterSpacing: interpolate(p, [0, 1], [size * 0.35, size * -0.02]),
				opacity: p,
				filter: `blur(${(1 - p) * 12}px)`,
				textShadow: '0 6px 30px rgba(0,0,0,0.45)',
			}}
		>
			{text}
		</div>
	);
};

const Pill: React.FC<{text: string; at: number; outline?: boolean; size?: number}> = ({
	text,
	at,
	outline,
	size = 44,
}) => {
	const s = usePop(at);
	return (
		<div
			style={{
				display: 'inline-block',
				transform: `scale(${s})`,
				opacity: Math.min(1, s * 1.5),
				padding: `${size * 0.32}px ${size * 0.7}px`,
				borderRadius: 999,
				fontFamily: FONT,
				fontWeight: 800,
				fontSize: size,
				letterSpacing: size * 0.06,
				color: outline ? AMBER : GREEN_DEEP,
				background: outline ? 'rgba(14,34,25,0.65)' : AMBER,
				border: outline ? `3px solid ${AMBER}` : 'none',
				margin: '0 12px',
				whiteSpace: 'nowrap',
			}}
		>
			{text}
		</div>
	);
};

// Feature label: left accent bar + uppercase word.
const Label: React.FC<{text: string; at: number}> = ({text, at}) => {
	const p = useAppear(at, 0.4);
	return (
		<div
			style={{
				position: 'absolute',
				left: 90,
				top: 1290,
				display: 'flex',
				alignItems: 'center',
				gap: 28,
				opacity: p,
				transform: `translateX(${(1 - p) * -60}px)`,
			}}
		>
			<div style={{width: 12, height: 110, background: AMBER, borderRadius: 6}} />
			<div
				style={{
					fontFamily: FONT,
					fontWeight: 900,
					fontSize: 104,
					color: '#fff',
					letterSpacing: -1,
					textShadow: '0 4px 24px rgba(0,0,0,0.6)',
				}}
			>
				{text}
			</div>
		</div>
	);
};

const Glow: React.FC<{x: string; y: string; size: number; at: number; flicker?: boolean}> = ({
	x,
	y,
	size,
	at,
	flicker,
}) => {
	const frame = useCurrentFrame();
	let o = interpolate(frame, [f(at), f(at) + 4], [0, 1], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});
	if (flicker && frame < f(at) + 8) o *= frame % 2 === 0 ? 1 : 0.35;
	return (
		<div
			style={{
				position: 'absolute',
				left: x,
				top: y,
				width: size,
				height: size * 0.8,
				transform: 'translate(-50%,-50%)',
				borderRadius: '50%',
				background: `radial-gradient(ellipse, rgba(255,181,71,0.55) 0%, rgba(255,181,71,0.15) 40%, rgba(255,181,71,0) 70%)`,
				mixBlendMode: 'screen',
				opacity: o,
			}}
		/>
	);
};

const WatchCut: React.FC<{height: number; x?: number; y?: number; sweepAt?: number}> = ({
	height,
	x = 540,
	y = 860,
	sweepAt = 0.3,
}) => {
	const frame = useCurrentFrame();
	const sweep = interpolate(frame, [f(sweepAt), f(sweepAt + 1.2)], [-60, 160], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});
	const float = Math.sin(frame / 22) * 8;
	const w = height * (544 / 882);
	return (
		<div
			style={{
				position: 'absolute',
				left: x - w / 2,
				top: y - height / 2 + float,
				width: w,
				height,
				filter: 'drop-shadow(0 40px 60px rgba(0,0,0,0.6))',
			}}
		>
			<Img src={staticFile('watch-cut.png')} style={{width: '100%', height: '100%'}} />
			<div
				style={{
					position: 'absolute',
					inset: 0,
					WebkitMaskImage: `url(${staticFile('watch-cut.png')})`,
					WebkitMaskSize: '100% 100%',
					background: `linear-gradient(115deg, rgba(255,255,255,0) ${sweep - 20}%, rgba(255,255,255,0.35) ${sweep}%, rgba(255,255,255,0) ${sweep + 20}%)`,
				}}
			/>
		</div>
	);
};

// AI-generated background plate (ElevenLabs / Seedance), cover-fit, muted.
const BgVideo: React.FC<{src: string; startSec?: number; rate?: number; dim?: number}> = ({
	src,
	startSec = 0,
	rate = 1,
	dim = 0.15,
}) => (
	<AbsoluteFill style={{background: '#000'}}>
		<OffthreadVideo
			src={staticFile(src)}
			startFrom={f(startSec)}
			playbackRate={rate}
			muted
			style={{width: '100%', height: '100%', objectFit: 'cover'}}
		/>
		<AbsoluteFill style={{background: '#000', opacity: dim}} />
	</AbsoluteFill>
);

// ---------- scenes ----------

// A. Hook 0 – 5.3
const Hook: React.FC = () => {
	const frame = useCurrentFrame();
	const bright = interpolate(frame, [f(0.35), f(1.4)], [0, 1], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});
	return (
		<AbsoluteFill style={{background: '#000'}}>
			<AbsoluteFill style={{opacity: bright}}>
				<Photo src="hand.jpg" origin="50% 46%" from={2.4} to={1.15} durSec={5.3} />
				<Vignette strength={0.85} />
			</AbsoluteFill>
			<Glow x="50%" y="46%" size={900} at={0.25} flicker />
			<BigWord text="QO'LINGIZGA" at={vo(3.26)} y={1380} size={128} color={AMBER} />
		</AbsoluteFill>
	);
};

// B. Model 5.3 – 9.3 (local)
const Model: React.FC = () => {
	const L = (t: number) => vo(t) - 5.3;
	return (
		<AbsoluteFill>
			<BgVideo src="bg-smoke.mp4" />
			<WatchCut height={900} y={820} sweepAt={0.4} />
			<BigWord text="CASIO B650" at={L(4.96)} y={1330} size={132} />
			<div style={{position: 'absolute', top: 1510, left: 0, right: 0, textAlign: 'center'}}>
				<Pill text="ALL BLACK" at={L(7.04)} />
				<Pill text="ORIGINAL" at={L(8.0)} outline />
			</div>
		</AbsoluteFill>
	);
};

// C. Features 9.3 – 17.6
const Stopwatch: React.FC<{at: number}> = ({at}) => {
	const frame = useCurrentFrame();
	const t = Math.max(0, (frame - f(at)) / FPS) * 1.0 + 12.0;
	const s = Math.floor(t);
	const cs = Math.floor((t - s) * 100);
	const p = useAppear(at, 0.3);
	return (
		<div
			style={{
				position: 'absolute',
				top: 1030,
				left: 0,
				right: 0,
				textAlign: 'center',
				fontFamily: '"DejaVu Sans Mono", monospace',
				fontWeight: 700,
				fontSize: 120,
				color: AMBER,
				opacity: p,
				textShadow: `0 0 30px rgba(255,181,71,0.7)`,
			}}
		>
			00:{String(s).padStart(2, '0')}.{String(cs).padStart(2, '0')}
		</div>
	);
};

const Features: React.FC = () => {
	const S = 9.3;
	const cuts = [S, vo(10.48), vo(11.68), vo(12.6), vo(13.44), vo(15.09), 17.6].map((t) => t - S);
	const seg = (i: number, node: React.ReactNode) => (
		<Sequence from={f(cuts[i])} durationInFrames={f(cuts[i + 1]) - f(cuts[i])}>
			<SceneFade>{node}</SceneFade>
		</Sequence>
	);
	const d = (i: number) => cuts[i + 1] - cuts[i];
	return (
		<AbsoluteFill style={{background: '#000'}}>
			{seg(
				0,
				<>
					<Photo src="hand.jpg" origin="50% 46%" from={2.3} to={2.7} durSec={d(0)} />
					<Vignette />
					<Label text="RETRO DISPLEY" at={0.15} />
				</>,
			)}
			{seg(
				1,
				<>
					<Photo src="flatlay.jpg" origin="53% 46%" from={2.6} to={2.2} durSec={d(1)} />
					<Glow x="53%" y="46%" size={1000} at={0.05} flicker />
					<Vignette />
					<Label text="LED" at={0.1} />
				</>,
			)}
			{seg(
				2,
				<>
					<GreenBg />
					<WatchCut height={760} y={720} sweepAt={0.1} />
					<Stopwatch at={0.05} />
					<Label text="SEKUNDOMER" at={0.1} />
				</>,
			)}
			{seg(
				3,
				<>
					<Photo src="hand.jpg" origin="55% 40%" from={1.9} to={2.3} durSec={d(3)} />
					<Vignette />
					<Label text="BUDILNIK" at={0.1} />
				</>,
			)}
			{seg(
				4,
				<>
					<BgVideo src="bg-water.mp4" startSec={0.5} dim={0.1} />
					<WatchCut height={820} y={760} sweepAt={0.2} />
					<Label text="5 BAR" at={0.1} />
					<div
						style={{
							position: 'absolute',
							left: 132,
							top: 1420,
							fontFamily: FONT,
							fontWeight: 600,
							fontSize: 46,
							color: 'rgba(255,255,255,0.85)',
						}}
					>
						suvdan himoya
					</div>
				</>,
			)}
			{seg(
				5,
				<>
					<BgVideo src="bg-smoke.mp4" startSec={2} dim={0.45} />
					<WatchCut height={900} y={800} sweepAt={0.2} />
					<BigWord text="BITTA QORA" at={0.25} y={1320} size={120} />
					<BigWord text="USLUB" at={0.55} y={1460} size={120} color={AMBER} />
				</>,
			)}
		</AbsoluteFill>
	);
};

// D + E. Store clip in slow motion 17.6 – 23.3 (one continuous shot)
const StoreClip: React.FC = () => {
	const frame = useCurrentFrame();
	const S = 17.6;
	const L = (t: number) => vo(t) - S;
	const eStart = 21.3 - S;
	const tint = interpolate(frame, [f(eStart), f(eStart + 0.4)], [0, 0.55], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});
	const dOut = interpolate(frame, [f(eStart - 0.15), f(eStart + 0.1)], [1, 0], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});
	const logo = usePop(L(21.36));
	return (
		<AbsoluteFill style={{background: '#000'}}>
			<OffthreadVideo src={staticFile('clip.mp4')} playbackRate={0.5} muted />
			<AbsoluteFill style={{background: GREEN_DEEP, opacity: tint}} />
			<Vignette strength={0.6} />
			<AbsoluteFill style={{opacity: dOut}}>
				<BigWord text="HAR KUNI." at={L(17.28)} y={1250} size={130} />
				<BigWord text="HAR JOYDA." at={L(18.29)} y={1400} size={130} color={AMBER} />
				<div
					style={{
						position: 'absolute',
						top: 1560,
						left: 0,
						right: 0,
						textAlign: 'center',
						fontFamily: FONT,
						fontWeight: 600,
						fontSize: 48,
						color: '#fff',
						opacity: interpolate(frame, [f(L(19.6)), f(L(19.9))], [0, 1], {
							extrapolateLeft: 'clamp',
							extrapolateRight: 'clamp',
						}),
					}}
				>
					doim to'g'ri tanlov
				</div>
			</AbsoluteFill>
			{frame >= f(eStart) && (
				<AbsoluteFill style={{alignItems: 'center'}}>
					<Img
						src={staticFile('logo-mark.png')}
						style={{
							position: 'absolute',
							top: 300,
							height: 300,
							transform: `scale(${logo})`,
							filter: 'drop-shadow(0 10px 30px rgba(0,0,0,0.5))',
						}}
					/>
					<BigWord text="FORTIME" at={L(21.36)} y={660} size={110} />
					<div style={{position: 'absolute', top: 1450, left: 0, right: 0, textAlign: 'center'}}>
						<Pill text="100% ORIGINAL" at={L(22.08)} />
					</div>
				</AbsoluteFill>
			)}
		</AbsoluteFill>
	);
};

// F. Price 23.3 – 25.0
const Price: React.FC = () => {
	const frame = useCurrentFrame();
	const S = 23.3;
	const land = vo(23.55) - S;
	const n = Math.round(
		interpolate(frame, [0, f(land)], [0, 55], {
			extrapolateRight: 'clamp',
			easing: Easing.out(Easing.cubic),
		}),
	);
	const punch = spring({frame: frame - f(land), fps: FPS, config: {damping: 9, stiffness: 220}});
	const scale = 1 + 0.12 * Math.sin(Math.min(1, punch) * Math.PI);
	return (
		<AbsoluteFill>
			<BgVideo src="bg-smoke.mp4" startSec={3.5} dim={0.2} />
			<WatchCut height={720} x={540} y={640} sweepAt={0.1} />
			<div
				style={{
					position: 'absolute',
					left: 0,
					right: 0,
					top: 1080,
					textAlign: 'center',
					fontFamily: FONT,
				}}
			>
				<div style={{fontWeight: 700, fontSize: 52, color: 'rgba(255,255,255,0.8)', letterSpacing: 4}}>
					NARXI
				</div>
				<div
					style={{
						fontWeight: 900,
						fontSize: 300,
						lineHeight: 1,
						color: AMBER,
						transform: `scale(${scale})`,
						transformOrigin: 'center center',
						textShadow: '0 0 50px rgba(255,181,71,0.35)',
					}}
				>
					{n}$
				</div>
			</div>
		</AbsoluteFill>
	);
};

// G. Delivery 25.0 – 29.6
const CITIES = ['TOSHKENT', 'SAMARQAND', 'BUXORO', "FARG'ONA", 'ANDIJON', 'NAMANGAN', 'NUKUS', 'QARSHI'];
const Delivery: React.FC = () => {
	const S = 25.0;
	const L = (t: number) => vo(t) - S;
	return (
		<AbsoluteFill>
			<BgVideo src="bg-streaks.mp4" dim={0.35} />
			<div style={{position: 'absolute', top: 230, left: 0, right: 0, textAlign: 'center'}}>
				<Pill text="CASIO B650 · 55$" at={0.05} outline size={38} />
			</div>
			<BigWord text="BUTUN O'ZBEKISTON" at={0.1} y={400} size={92} />
			<BigWord text="BO'YLAB YETKAZIB" at={0.3} y={510} size={92} />
			<BigWord text="BERISH" at={0.5} y={620} size={92} color={AMBER} />
			<div
				style={{
					position: 'absolute',
					top: 820,
					left: 140,
					right: 140,
					display: 'grid',
					gridTemplateColumns: '1fr 1fr',
					rowGap: 36,
					columnGap: 40,
				}}
			>
				{CITIES.map((c, i) => (
					<City key={c} name={c} at={0.6 + i * 0.22} />
				))}
			</div>
		</AbsoluteFill>
	);
};

const City: React.FC<{name: string; at: number}> = ({name, at}) => {
	const frame = useCurrentFrame();
	const p = useAppear(at, 0.3);
	const ring = interpolate(frame, [f(at), f(at + 0.7)], [0, 1], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});
	return (
		<div style={{display: 'flex', alignItems: 'center', gap: 22, opacity: p}}>
			<div style={{position: 'relative', width: 22, height: 22}}>
				<div style={{position: 'absolute', inset: 0, borderRadius: '50%', background: AMBER}} />
				<div
					style={{
						position: 'absolute',
						inset: -ring * 22,
						borderRadius: '50%',
						border: `3px solid ${AMBER}`,
						opacity: 1 - ring,
					}}
				/>
			</div>
			<div style={{fontFamily: FONT, fontWeight: 700, fontSize: 48, color: '#fff', letterSpacing: 1}}>
				{name}
			</div>
		</div>
	);
};

// H. CTA 28.15 – 31.5
const CTA: React.FC = () => {
	const frame = useCurrentFrame();
	const S = 28.15;
	const clickAt = 1.25;
	const btn = usePop(vo(27.94) - S);
	const press = interpolate(frame, [f(clickAt), f(clickAt) + 3, f(clickAt) + 7], [1, 0.92, 1], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});
	const cx = interpolate(frame, [f(0.5), f(clickAt)], [960, 830], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
		easing: ease,
	});
	const cy = interpolate(frame, [f(0.5), f(clickAt)], [1750, 1275], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
		easing: ease,
	});
	const cursorO = interpolate(frame, [f(0.4), f(0.6), f(2.2), f(2.5)], [0, 1, 1, 0], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});
	const handle = useAppear(1.6, 0.5);
	return (
		<AbsoluteFill style={{background: '#000'}}>
			<Photo src="hand.jpg" origin="50% 46%" from={1.15} to={1.35} durSec={3.4} />
			<Vignette strength={0.85} />
			<Glow x="50%" y="46%" size={900} at={2.9} flicker />
			<Img
				src={staticFile('logo-mark.png')}
				style={{position: 'absolute', top: 120, left: 490, height: 140, opacity: handle}}
			/>
			<div
				style={{
					position: 'absolute',
					top: 1200,
					left: 0,
					right: 0,
					display: 'flex',
					justifyContent: 'center',
				}}
			>
				<div
					style={{
						transform: `scale(${btn * press})`,
						background: GREEN,
						border: `3px solid ${AMBER}`,
						borderRadius: 999,
						padding: '34px 70px',
						fontFamily: FONT,
						fontWeight: 900,
						fontSize: 66,
						color: '#fff',
						letterSpacing: 2,
						boxShadow: frame >= f(clickAt) ? `0 0 60px rgba(255,181,71,0.55)` : '0 20px 50px rgba(0,0,0,0.5)',
					}}
				>
					DIRECT'GA YOZING
				</div>
			</div>
			<div
				style={{
					position: 'absolute',
					top: 1400,
					left: 0,
					right: 0,
					textAlign: 'center',
					fontFamily: FONT,
					fontWeight: 700,
					fontSize: 58,
					color: '#fff',
					opacity: handle,
					transform: `translateY(${(1 - handle) * 20}px)`,
				}}
			>
				@fortime.uz
			</div>
			<svg
				width={70}
				height={70}
				viewBox="0 0 24 24"
				style={{position: 'absolute', left: cx, top: cy, opacity: cursorO, filter: 'drop-shadow(0 4px 8px rgba(0,0,0,0.6))'}}
			>
				<path d="M4 2 L4 20 L9 15 L12.5 22 L15.5 20.5 L12 13.8 L19 13.8 Z" fill="#fff" stroke="#000" strokeWidth={1.2} />
			</svg>
		</AbsoluteFill>
	);
};

// ---------- audio ----------
const Sfx: React.FC<{at: number; src: string; vol?: number}> = ({at, src, vol = 1}) => (
	<Sequence from={Math.max(0, f(at))}>
		<Audio src={staticFile(`sfx/${src}.wav`)} volume={vol} />
	</Sequence>
);

const SoundDesign: React.FC = () => (
	<>
		<Audio
			src={staticFile('music-el.mp3')}
			volume={(fr) =>
				interpolate(fr, [0, f(0.35), f(29.7), f(30.1), f(31.0), f(31.5)], [0.75, 0.3, 0.3, 0.75, 0.75, 0], {
					extrapolateRight: 'clamp',
				})
			}
		/>
		<Sequence from={f(OFF)}>
			<Audio src={staticFile('vo.wav')} volume={1} />
		</Sequence>
		<Sfx at={0.2} src="beep" vol={0.9} />
		<Sfx at={vo(3.1)} src="whoosh" vol={0.5} />
		<Sfx at={5.2} src="whoosh" vol={0.45} />
		<Sfx at={vo(4.96)} src="tick" />
		<Sfx at={vo(7.04)} src="pop" vol={0.7} />
		<Sfx at={vo(8.0)} src="pop" vol={0.7} />
		{[9.3, vo(10.48), vo(11.68), vo(12.6), vo(13.44), vo(15.09)].map((t) => (
			<Sfx key={t} at={t} src="tick" vol={0.4} />
		))}
		<Sfx at={vo(10.48)} src="beep" vol={0.35} />
		<Sfx at={17.5} src="whoosh" vol={0.45} />
		<Sfx at={21.25} src="whoosh" vol={0.4} />
		<Sfx at={vo(22.08)} src="pop" vol={0.7} />
		{[0, 0.08, 0.16, 0.24, 0.32, 0.4, 0.5].map((d) => (
			<Sfx key={d} at={23.35 + d} src="tick" vol={0.3} />
		))}
		<Sfx at={vo(23.55)} src="hit" vol={0.9} />
		<Sfx at={24.95} src="whoosh" vol={0.4} />
		{CITIES.map((_, i) => (
			<Sfx key={i} at={25.6 + i * 0.22} src="tick" vol={0.2} />
		))}
		<Sfx at={28.1} src="whoosh" vol={0.3} />
		<Sfx at={28.15 + 1.25} src="click" vol={0.9} />
		<Sfx at={28.15 + 2.9} src="beep" vol={0.6} />
	</>
);

export const Main: React.FC = () => (
	<AbsoluteFill style={{background: '#000'}}>
		<Scene from={0} to={5.3}>
			<Hook />
		</Scene>
		<Scene from={5.3} to={9.3}>
			<Model />
		</Scene>
		<Scene from={9.3} to={17.6}>
			<Features />
		</Scene>
		<Scene from={17.6} to={23.3}>
			<StoreClip />
		</Scene>
		<Scene from={23.3} to={25.0}>
			<Price />
		</Scene>
		<Scene from={25.0} to={28.15}>
			<Delivery />
		</Scene>
		<Scene from={28.15} to={31.5}>
			<CTA />
		</Scene>
		<SoundDesign />
	</AbsoluteFill>
);

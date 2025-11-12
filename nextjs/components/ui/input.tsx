import * as React from "react";

import { cn } from "@/lib/utils";

function Input({ className, type, ...props }: React.ComponentProps<"input">) {
	return (
		<input
			type={type}
			data-slot="input"
			className={cn(
				"file:text-foreground placeholder:text-muted-foreground selection:bg-primary selection:text-primary-foreground dark:bg-input/30 border-input h-9 w-full min-w-0 rounded-md border bg-transparent px-3 py-1 text-base shadow-xs transition-[color,box-shadow] outline-none file:inline-flex file:h-7 file:border-0 file:bg-transparent file:text-sm file:font-medium disabled:pointer-events-none disabled:cursor-not-allowed disabled:opacity-50 md:text-sm",
				"focus-visible:border-ring focus-visible:ring-ring/50 focus-visible:ring-[3px]",
				"aria-invalid:ring-destructive/20 dark:aria-invalid:ring-destructive/40 aria-invalid:border-destructive",
				className
			)}
			{...props}
		/>
	);
}

type NumberInputProps = Omit<
	React.InputHTMLAttributes<HTMLInputElement>,
	"type" | "onChange"
> & {
	value: number;
	onChange: (value: number) => void;
};

const NumberInput = ({
	value,
	onChange,
	className,
	...props
}: NumberInputProps) => {
	const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
		const val = e.target.value;

		// Si on efface tout -> 0
		if (val === "") {
			onChange(0);
			return;
		}

		// Autorise uniquement les chiffres
		if (/^[0-9]+$/.test(val)) {
			onChange(Number(val));
		}
	};

	return (
		<Input
			type="text"
			inputMode="numeric"
			pattern="[0-9]*"
			value={value.toString()}
			onChange={handleChange}
			className={cn(
				"appearance-none [appearance:textfield] [&::-webkit-inner-spin-button]:appearance-none [&::-webkit-outer-spin-button]:appearance-none",
				className
			)}
			{...props}
		/>
	);
};

export { Input, NumberInput };

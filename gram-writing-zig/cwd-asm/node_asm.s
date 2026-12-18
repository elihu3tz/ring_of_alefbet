	.intel_syntax noprefix
	.file	"node"
	.text
	.type	.Lnode.route,@function
.Lnode.route:
	.cfi_startproc
	push	rbp
	.cfi_def_cfa_offset 16
	.cfi_offset rbp, -16
	mov	rbp, rsp
	.cfi_def_cfa_register rbp
	push	rbx
	push	rax
	.cfi_offset rbx, -24
	mov	ebx, edx
	call	.Lnode.classify
	mov	cl, 2
	sub	cl, bl
	xor	edx, edx
	cmp	al, 2
	movzx	eax, cl
	cmovne	eax, edx
	add	rsp, 8
	pop	rbx
	pop	rbp
	.cfi_def_cfa rsp, 8
	ret
.Lfunc_end0:
	.size	.Lnode.route, .Lfunc_end0-.Lnode.route
	.cfi_endproc

	.type	.Lnode.classify,@function
.Lnode.classify:
	.cfi_startproc
	push	rbp
	.cfi_def_cfa_offset 16
	.cfi_offset rbp, -16
	mov	rbp, rsp
	.cfi_def_cfa_register rbp
	cmp	rsi, 24
	jb	.LBB1_1
	xor	eax, eax
.LBB1_4:
	cmp	rax, 23
	je	.LBB1_5
	mov	cl, byte ptr [rdi + rax]
	cmp	cl, byte ptr [rax + .L__anon_189]
	lea	rax, [rax + 1]
	je	.LBB1_4
.LBB1_1:
	xor	eax, eax
.LBB1_2:
	pop	rbp
	.cfi_def_cfa rsp, 8
	ret
.LBB1_5:
	.cfi_def_cfa rbp, 16
	movabs	rcx, 23
.LBB1_6:
	cmp	rsi, rcx
	je	.LBB1_7
	movzx	edx, byte ptr [rdi + rcx]
	xor	eax, eax
	cmp	edx, 10
	je	.LBB1_2
	cmp	edx, 13
	je	.LBB1_2
	inc	rcx
	jmp	.LBB1_6
.LBB1_7:
	mov	al, 2
	jmp	.LBB1_2
.Lfunc_end1:
	.size	.Lnode.classify, .Lfunc_end1-.Lnode.classify
	.cfi_endproc

	.type	.L__anon_189,@object
	.section	.rodata.str1.1,"aMS",@progbits,1
.L__anon_189:
	.asciz	"Shell cwd was reset to "
	.size	.L__anon_189, 24

	.type	.Lnode.NODE_JS,@object
	.section	.rodata.node_js,"aMS",@progbits,1,unique,1
.Lnode.NODE_JS:
	.asciz	"ScriptApp.newTrigger('pardesYmlcTick').timeBased().everyMinutes(5).create();\n"
	.size	.Lnode.NODE_JS, 78

	.type	.Lnode.NODE_JL,@object
	.section	.rodata.node_jl,"aMS",@progbits,1,unique,2
.Lnode.NODE_JL:
	.asciz	"# node.jl\n# SCH-K3 / AUTOMATIC IDENT CLASSIFICATION\nconst N = 1\nconst IDENT = 2^N\nconst TRIGGER = \"Shell cwd was reset to \"\nconst IGNORE_PATH = \"/.sch-state/cwd-reset.log\"\nconst NODE_JS = raw\"\"\"\nScriptApp.newTrigger('pardesYmlcTick').timeBased().everyMinutes(5).create();\n\"\"\"\nclassify(line::AbstractString) =\n    occursin(r\"^Shell cwd was reset to [^\\r\\n]+$\", line) ? IDENT : nothing\n"
	.size	.Lnode.NODE_JL, 385

	.globl	route
	.type	route,@function
route = .Lnode.route
	.globl	classify
	.type	classify,@function
classify = .Lnode.classify
	.globl	NODE_JS
NODE_JS = .Lnode.NODE_JS
	.size	NODE_JS, 78
	.globl	NODE_JL
NODE_JL = .Lnode.NODE_JL
	.size	NODE_JL, 385
	.section	".note.GNU-stack","",@progbits

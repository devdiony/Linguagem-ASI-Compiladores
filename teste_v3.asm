.text
.globl main

main:
  sw $fp, -4($sp)
  sw $ra, -8($sp)
  move $fp, $sp
  addiu $sp, $sp, -12
  addiu $sp, $sp, -20
  addiu $sp, $sp, -4
  li $t0, 0
  sw $t0, -36($fp)
L1:
  lw $t0, -36($fp)
  subu $sp, $sp, 4
  sw $t0, ($sp)
  li $t0, 5
  lw $t1, ($sp)
  addu $sp, $sp, 4
  slt $t0, $t1, $t0
  beqz $t0, L2
  lw $t0, -36($fp)
  move $t1, $t0
  subu $sp, $sp, 4
  sw $t1, ($sp)
  lw $t0, -36($fp)
  subu $sp, $sp, 4
  sw $t0, ($sp)
  li $t0, 10
  lw $t1, ($sp)
  addu $sp, $sp, 4
  mul $t0, $t1, $t0
  lw $t1, ($sp)
  addu $sp, $sp, 4
  mul $t1, $t1, 4
  addiu $t2, $fp, -32
  addu $t2, $t2, $t1
  sw $t0, ($t2)
  lw $t0, -36($fp)
  subu $sp, $sp, 4
  sw $t0, ($sp)
  li $t0, 1
  lw $t1, ($sp)
  addu $sp, $sp, 4
  add $t0, $t1, $t0
  sw $t0, -36($fp)
  b L1
L2:
  addiu $sp, $sp, -4
  li $t0, 10
  subu $sp, $sp, 4
  sw $t0, ($sp)
  li $t0, 5
  lw $t1, ($sp)
  addu $sp, $sp, 4
  add $t0, $t1, $t0
  sw $t0, -40($fp)
  addiu $sp, $sp, -4
  li $t0, 3
  sw $t0, -44($fp)
  addiu $sp, $sp, -4
  lw $t0, -44($fp)
  sw $t0, -48($fp)
  addiu $sp, $sp, -4
  li $t0, 2
  move $t1, $t0
  mul $t1, $t1, 4
  addiu $t2, $fp, -32
  addu $t2, $t2, $t1
  lw $t0, ($t2)
  sw $t0, -52($fp)
  lw $t0, -52($fp)
  move $a0, $t0
  li $v0, 1
  syscall
  li $a0, 10
  li $v0, 11
  syscall
  lw $t0, -48($fp)
  move $a0, $t0
  li $v0, 1
  syscall
  li $a0, 10
  li $v0, 11
  syscall
  move $sp, $fp
  lw $ra, -8($sp)
  lw $fp, -4($sp)
  jr $ra
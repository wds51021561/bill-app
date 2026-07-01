import { Entity, PrimaryGeneratedColumn, Column } from 'typeorm'

@Entity()
export class Expense {
    @PrimaryGeneratedColumn()
    id: number

    @Column({ type: 'text' })
    month_date: string

    @Column({ type: 'text' })
    date: string

    @Column({ type: 'text' })
    category: string

    @Column({ type: 'text' })
    name: string

    @Column({ type: 'real' })
    amount: number

    @Column({ type: 'text', nullable: true })
    remark: string | null

    @Column({ type: 'text', nullable: true })
    flag: string | null

    @Column({ type: 'datetime', default: () => 'CURRENT_TIMESTAMP' })
    created_at: Date
}

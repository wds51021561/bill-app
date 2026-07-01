import { Entity, PrimaryGeneratedColumn, Column } from 'typeorm'

@Entity()
export class ExpenseCategory {
    @PrimaryGeneratedColumn()
    id: number

    @Column({ type: 'text', unique: true })
    name: string

    @Column({ type: 'integer', default: 0 })
    sort_order: number

    @Column({ type: 'datetime', default: () => 'CURRENT_TIMESTAMP' })
    created_at: Date
}

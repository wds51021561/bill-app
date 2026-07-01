import { Entity, PrimaryGeneratedColumn, Column } from 'typeorm'

@Entity()
export class TfRecordWorkflow {
    @PrimaryGeneratedColumn()
    id: number

    @Column({ type: 'text', unique: true })
    name: string

    @Column({ type: 'text', default: '' })
    icon: string

    @Column({ type: 'datetime', default: () => 'CURRENT_TIMESTAMP' })
    created_at: Date
}
